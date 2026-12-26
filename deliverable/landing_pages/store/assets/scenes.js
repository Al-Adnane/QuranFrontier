/* 3D objects for the storefront (v2).
 * Each object is built in the browser from its own parameters with three.js r150,
 * loaded as a classic script (assets/vendor/three.min.js) so it works from file://.
 * Keys match data-scene. Proportions are design-view values, not measurements.
 * Zoom: focus the viewer, then + and - keys. Wheel scrolls the page.
 */
(function () {
  "use strict";
  var TAU = Math.PI * 2;
  var REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function hasWebGL() {
    try {
      var c = document.createElement("canvas");
      return !!(c.getContext("webgl") || c.getContext("experimental-webgl"));
    } catch (e) { return false; }
  }

  function mat(color, o) {
    var p = { color: color, roughness: 0.5, metalness: 0.08 };
    for (var k in (o || {})) p[k] = o[k];
    return new THREE.MeshStandardMaterial(p);
  }

  // n-point star outline (2n vertices) with an optional central hole.
  function starShape(n, ro, ri, holeR) {
    var s = new THREE.Shape();
    for (var i = 0; i <= 2 * n; i++) {
      var a = (i * Math.PI) / n - Math.PI / 2;
      var r = i % 2 === 0 ? ro : ri;
      var x = Math.cos(a) * r, y = Math.sin(a) * r;
      if (i === 0) s.moveTo(x, y); else s.lineTo(x, y);
    }
    s.closePath();
    if (holeR) {
      var h = new THREE.Path();
      h.absarc(0, 0, holeR, 0, TAU, true);
      s.holes.push(h);
    }
    return s;
  }

  function extrude(shape, depth, m) {
    var g = new THREE.ExtrudeGeometry(shape, { depth: depth, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.01, bevelSegments: 2, curveSegments: 28 });
    return new THREE.Mesh(g, m);
  }

  function lights(scene, warm) {
    scene.add(new THREE.AmbientLight(0xffffff, 0.55));
    var key = new THREE.DirectionalLight(warm ? 0xffe7c2 : 0xfff6ea, 1.0);
    key.position.set(3, 5, 6);
    scene.add(key);
    var fill = new THREE.DirectionalLight(0xa9c3d6, 0.35);
    fill.position.set(-5, -1, -3);
    scene.add(fill);
  }

  function make(el, opts) {
    var w = el.clientWidth || 480, h = el.clientHeight || 420;
    var renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, opts.preview ? 1 : 2));
    renderer.setSize(w, h);
    el.appendChild(renderer.domElement);
    var scene = new THREE.Scene();
    var camera = new THREE.PerspectiveCamera(opts.preview ? 40 : 34, w / h, 0.1, 100);
    camera.position.set(0, 0, opts.preview ? 8.6 : 9.4);
    lights(scene, !!opts.warm);
    var group = new THREE.Group();
    scene.add(group);
    return {
      el: el, preview: !!opts.preview, renderer: renderer, scene: scene, camera: camera, group: group,
      rot: { x: opts.preview ? 0.28 : 0.2, y: opts.startY || 0.5 }, auto: !REDUCED, down: false,
      lastX: 0, lastY: 0, sway: 0, zoom: opts.preview ? 8.6 : 9.4, label: null, derive: null
    };
  }

  function controls(ctx) {
    if (ctx.preview) return;
    var el = ctx.el;
    el.setAttribute("tabindex", "0");
    el.setAttribute("role", "img");
    el.addEventListener("pointerdown", function (e) {
      ctx.down = true; ctx.lastX = e.clientX; ctx.lastY = e.clientY;
      if (el.setPointerCapture) el.setPointerCapture(e.pointerId);
      el.focus({ preventScroll: true });
    });
    el.addEventListener("pointermove", function (e) {
      if (!ctx.down) return;
      ctx.rot.y += (e.clientX - ctx.lastX) * 0.009;
      ctx.rot.x = Math.max(-1.1, Math.min(1.1, ctx.rot.x + (e.clientY - ctx.lastY) * 0.009));
      ctx.lastX = e.clientX; ctx.lastY = e.clientY;
    });
    window.addEventListener("pointerup", function () { ctx.down = false; });
    el.addEventListener("keydown", function (e) {
      if (e.key === "+" || e.key === "=") { ctx.zoom = Math.max(4.5, ctx.zoom - 0.6); e.preventDefault(); }
      if (e.key === "-" || e.key === "_") { ctx.zoom = Math.min(12, ctx.zoom + 0.6); e.preventDefault(); }
      if (e.key === "ArrowLeft") { ctx.rot.y -= 0.2; e.preventDefault(); }
      if (e.key === "ArrowRight") { ctx.rot.y += 0.2; e.preventDefault(); }
    });
  }

  function loop(ctx, animate) {
    var t0 = performance.now(), last = t0;
    (function frame(now) {
      requestAnimationFrame(frame);
      var t = (now - t0) / 1000, dt = (now - last) / 1000; last = now;
      if (ctx.auto && !ctx.down) ctx.rot.y += dt * 0.22;
      ctx.camera.position.z += (ctx.zoom - ctx.camera.position.z) * 0.12;
      ctx.group.rotation.set(ctx.rot.x, ctx.rot.y, ctx.sway);
      if (animate) animate(t, ctx);
      ctx.renderer.render(ctx.scene, ctx.camera);
    })(t0);
  }

  var SCENES = {
    // Muqarnas lamp: three staggered tiers of brass slats, star rings top and bottom, a warm bulb inside.
    muqarnas: function (ctx) {
      var brass = mat(0xc49a4e, { metalness: 0.75, roughness: 0.3, emissive: 0x2a1a00, emissiveIntensity: 0.4 });
      [{ r: 1.2, y: 0.95 }, { r: 1.6, y: 0 }, { r: 1.2, y: -0.95 }].forEach(function (t, i) {
        for (var k = 0; k < 16; k++) {
          var a = (k / 16) * TAU + (i % 2 ? Math.PI / 16 : 0);
          var slat = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.82, 0.035), brass);
          slat.position.set(Math.cos(a) * t.r, t.y, Math.sin(a) * t.r);
          slat.lookAt(0, t.y, 0);
          ctx.group.add(slat);
        }
      });
      [2.0, -2.0].forEach(function (y) {
        var ring = extrude(starShape(8, 1.5, 0.95, 0.92), 0.04, brass);
        ring.rotation.x = Math.PI / 2;
        ring.position.y = y;
        ctx.group.add(ring);
      });
      var bulb = new THREE.Mesh(new THREE.SphereGeometry(0.22, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffd58a }));
      ctx.group.add(bulb);
      ctx.group.add(new THREE.PointLight(0xffc56b, 1.6, 8));
    },

    // Rosette: layers and fold come from the derivation for 112:1 (data-derive).
    rosette: function (ctx) {
      var d = ctx.derive || { fold: 8, layers: 2, inner: 0.55 };
      var brass = mat(0xb08a47, { metalness: 0.7, roughness: 0.32 });
      for (var L = 0; L < d.layers; L++) {
        var ro = 1.95 - L * 0.45;
        var layer = extrude(starShape(d.fold, ro, ro * d.inner + 0.12, ro * 0.3), 0.08, brass);
        layer.rotation.z = (L * Math.PI) / d.fold;
        layer.position.z = L * 0.34 - ((d.layers - 1) * 0.34) / 2;
        ctx.group.add(layer);
      }
      var rod = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.4, 14), brass);
      rod.rotation.x = Math.PI / 2;
      ctx.group.add(rod);
    },

    // Seed packets: a printed card, drawn on a canvas, on a sealed pouch.
    packet: function (ctx) {
      var label = ctx.label || { title: "Ayah garden", arabic: "", ref: "" };
      var c = document.createElement("canvas");
      c.width = 512; c.height = 704;
      var g = c.getContext("2d");
      g.fillStyle = "#F1EBDC"; g.fillRect(0, 0, c.width, c.height);
      g.strokeStyle = "#7E3A2F"; g.lineWidth = 6; g.strokeRect(34, 34, c.width - 68, c.height - 68);
      g.fillStyle = "#1C2220"; g.textAlign = "center";
      g.font = "46px Georgia, serif"; g.fillText(label.title, 256, 160);
      g.font = "78px 'Geeza Pro', 'Amiri', serif"; g.fillText(label.arabic, 256, 310);
      g.font = "30px Georgia, serif"; g.fillStyle = "#7E3A2F"; g.fillText(label.ref, 256, 390);
      g.fillStyle = "#4b524f"; g.font = "24px Georgia, serif"; g.fillText("Seed packet", 256, 640);
      var tex = new THREE.CanvasTexture(c);
      tex.anisotropy = 4;
      var edge = mat(0xe2d7bd, { roughness: 0.85 });
      var face = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.55 });
      ctx.group.add(new THREE.Mesh(new THREE.BoxGeometry(1.5, 2.1, 0.12), [edge, edge, edge, edge, face, edge]));
      ctx.auto = !REDUCED && !ctx.preview;
    },

    // Brass web: spokes, spiral rings, cord. Sways gently.
    web: function (ctx) {
      var brass = mat(0xc49a4e, { metalness: 0.9, roughness: 0.28 });
      ctx.group.add(new THREE.Mesh(new THREE.TorusGeometry(1.55, 0.035, 14, 140), brass));
      var pts = [];
      for (var s = 0; s < 12; s++) {
        var a = (s / 12) * TAU;
        pts.push(0, 0, 0, Math.cos(a) * 1.55, Math.sin(a) * 1.55, 0);
      }
      for (var r = 0.3; r < 1.55; r += 0.18) {
        for (var k = 0; k < 56; k++) {
          var a1 = (k / 56) * TAU, a2 = ((k + 1) / 56) * TAU;
          pts.push(Math.cos(a1) * r, Math.sin(a1) * r, 0, Math.cos(a2) * r, Math.sin(a2) * r, 0);
        }
      }
      var geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
      ctx.group.add(new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0xe9cf86 })));
      var cord = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.3, 8), mat(0x1c2220));
      cord.position.y = 2.2;
      ctx.group.add(cord);
      ctx.group.position.y = -0.2;
      ctx.swayAmp = 0.1;
    },

    // Tunnel box: wooden block, three tunnel openings, a sliding lid.
    box: function (ctx) {
      var wood = mat(0x9c6b3c, { roughness: 0.72 });
      var dark = mat(0x120a05, { roughness: 0.9 });
      ctx.group.add(new THREE.Mesh(new THREE.BoxGeometry(2.2, 1.0, 1.4), wood));
      var lid = new THREE.Mesh(new THREE.BoxGeometry(2.26, 0.1, 1.46), mat(0xb27c49, { roughness: 0.6 }));
      lid.position.y = 0.55;
      ctx.group.add(lid);
      [-0.7, 0, 0.7].forEach(function (x) {
        var tunnel = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.05, 32), dark);
        tunnel.rotation.x = Math.PI / 2;
        tunnel.position.set(x, 0, 0.72);
        ctx.group.add(tunnel);
      });
      ctx.lid = lid;
    },

    // Amber gnat: resin body with a sealed gnat, on a brass loop.
    gnat: function (ctx) {
      var resin = new THREE.MeshPhysicalMaterial({
        color: 0xd98a1c, transparent: true, opacity: 0.6, roughness: 0.12, metalness: 0,
        emissive: 0x3a1d00, emissiveIntensity: 0.35
      });
      var body = new THREE.Mesh(new THREE.SphereGeometry(0.95, 56, 40), resin);
      body.scale.set(0.95, 1.25, 0.55);
      ctx.group.add(body);
      var gnat = new THREE.Mesh(new THREE.SphereGeometry(0.16, 18, 12), mat(0x161616, { roughness: 0.8 }));
      gnat.scale.set(1.3, 0.6, 0.7);
      gnat.position.set(0, -0.15, 0.05);
      ctx.group.add(gnat);
      var wingMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.35, side: THREE.DoubleSide });
      [-1, 1].forEach(function (s) {
        var wing = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 0.14), wingMat);
        wing.position.set(0.05 * s, -0.05, 0.08);
        wing.rotation.z = s * 0.4;
        ctx.group.add(wing);
      });
      var loop = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.05, 14, 44), mat(0xc49a4e, { metalness: 0.9, roughness: 0.3 }));
      loop.position.y = 1.5;
      ctx.group.add(loop);
    }
  };

  var ANIM = {
    web: function (t, c) { c.sway = Math.sin(t * 0.9) * (c.swayAmp || 0.1); },
    box: function (t, c) { if (c.lid) c.lid.position.x = Math.sin(t * 0.8) * 0.35; }
  };

  function readJSON(el, attr) {
    var v = el.getAttribute(attr);
    if (!v) return null;
    try { return JSON.parse(v); } catch (e) { return null; }
  }

  function init() {
    var viewers = document.querySelectorAll(".viewer[data-scene]");
    var previews = document.querySelectorAll("[data-scene-preview]");
    if (!window.THREE || !hasWebGL()) {
      viewers.forEach(function (el) { el.querySelector(".fallback").style.display = "flex"; el.querySelector(".loading").style.display = "none"; });
      previews.forEach(function (el) { el.style.display = "none"; });
      return;
    }
    viewers.forEach(function (el) {
      var key = el.getAttribute("data-scene");
      if (!SCENES[key]) return;
      var ctx = make(el, { warm: key === "muqarnas" || key === "gnat", startY: key === "packet" ? 0.35 : 0.5 });
      ctx.label = readJSON(el, "data-label");
      ctx.derive = readJSON(el, "data-derive");
      SCENES[key](ctx);
      controls(ctx);
      loop(ctx, ANIM[key]);
      el.classList.add("ready");
    });
    previews.forEach(function (el) {
      var key = el.getAttribute("data-scene-preview");
      if (!SCENES[key]) return;
      var ctx = make(el, { preview: true, warm: key === "muqarnas" || key === "gnat", startY: 0.5 });
      ctx.label = readJSON(el, "data-label");
      ctx.derive = readJSON(el, "data-derive");
      SCENES[key](ctx);
      loop(ctx, ANIM[key]);
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
