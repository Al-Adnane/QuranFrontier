#!/usr/bin/env bash
# download_all.sh — Pre-Quranic sacred texts corpus (archive.org, public domain)
set -uo pipefail
BASE="$(cd "$(dirname "$0")" && pwd)"
LOG="$BASE/download.log"
ERRORS=0

log()  { echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }
ok()   { echo "  ✓ $*" | tee -a "$LOG"; }
fail() { echo "  ✗ $*" | tee -a "$LOG"; ERRORS=$((ERRORS+1)); }

ia_get() {
  # ia_get <identifier> <remote_filename> <local_dest>
  local id="$1" file="$2" dest="$3"
  mkdir -p "$(dirname "$dest")"
  if [[ -f "$dest" && -s "$dest" ]]; then
    ok "skip (exists): $(basename "$dest")"
    return
  fi
  local url="https://archive.org/download/${id}/$(python3 -c "import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1]))" "$file")"
  if curl -sSL --retry 5 --retry-delay 5 --connect-timeout 60 --max-time 3600 \
       -o "$dest" "$url"; then
    local sz; sz=$(wc -c < "$dest")
    if [[ "$sz" -gt 50000 ]]; then
      ok "$(basename "$dest")  ($(numfmt --to=iec "$sz" 2>/dev/null || echo "${sz}b"))"
    else
      rm -f "$dest"
      fail "too small ($sz b): $file"
    fi
  else
    rm -f "$dest"
    fail "curl failed: $url"
  fi
}

echo "" > "$LOG"
log "=== Codex Primordialis — Corpus Download (archive.org) ==="

# ── VEDIC: Rigveda Sanskrit ──────────────────────────────────────────────────
log "── Rigveda Sanskrit"
D="$BASE/vedic/rigveda"
ia_get "Rigvedcollection" "Rigveda Sanhita_v1.pdf"            "$D/Rigveda_Sanhita_v1.pdf"
ia_get "Rigvedcollection" "Rigved Sanhita_v2.pdf"             "$D/Rigveda_Sanhita_v2.pdf"
ia_get "Rigvedcollection" "Rigveda with Commentaries Part I.pdf"   "$D/Rigveda_Commentary_I.pdf"
ia_get "Rigvedcollection" "Rigveda with Commentaries Part II.pdf"  "$D/Rigveda_Commentary_II.pdf"
ia_get "Rigvedcollection" "Rigveda with Commentaries Part IV.pdf"  "$D/Rigveda_Commentary_IV.pdf"
ia_get "Rigvedcollection" "Rigveda with Commentaries Part V.pdf"   "$D/Rigveda_Commentary_V.pdf"
ia_get "Rigvedcollection" "Rigveda with Commentaries Part VI.pdf"  "$D/Rigveda_Commentary_VI.pdf"
ia_get "Rigvedcollection" "Rigveda with Commentaries Part VII.pdf" "$D/Rigveda_Commentary_VII.pdf"
ia_get "Rigvedcollection" "Rigveda with Commentaries Part VIII.pdf" "$D/Rigveda_Commentary_VIII.pdf"
ia_get "Rigvedcollection" "Aitareya Aranyaka.pdf"             "$D/Aitareya_Aranyaka.pdf"
ia_get "Rigvedcollection" "Aitareya Brahmanam complete.pdf"   "$D/Aitareya_Brahmanam.pdf"
ia_get "Rigvedcollection" "Kaushitaki Brahmana Upanishad.pdf" "$D/Kaushitaki_Brahmana_Upanishad.pdf"
ia_get "Rigvedcollection" "rigveda_presayan commentry.pdf"    "$D/Rigveda_Sayana_Commentary.pdf"

# ── VEDIC: Sama Veda ─────────────────────────────────────────────────────────
log "── Sama Veda Sanskrit"
D="$BASE/vedic/samaveda"
ia_get "samavedaSanskrit" "Sama-Veda_Sanhita.pdf" \
  "$D/Samaveda_Sanskrit.pdf" || \
ia_get "samaveda00unkngoog" "samaveda00unkngoog.pdf" "$D/Samaveda_Sanskrit.pdf" || true

# ── VEDIC: Atharva Veda ──────────────────────────────────────────────────────
log "── Atharva Veda Sanskrit"
D="$BASE/vedic/atharvaveda"
ia_get "Rigvedcollection" "Tandya-Mahabrahmana_vol1.pdf" "$D/Tandya_Mahabrahmana_v1.pdf"
ia_get "Rigvedcollection" "Tandya-Mahabrahmana_vol2.pdf" "$D/Tandya_Mahabrahmana_v2.pdf"

# ── VEDIC: Bhagavad Gita Sanskrit ───────────────────────────────────────────
log "── Bhagavad Gita Sanskrit"
D="$BASE/vedic/bhagavad_gita"
ia_get "BhagavadGitaInSanskritLanguage" \
  "Bhagavad Gita in Sanskrit Language.pdf" "$D/Bhagavad_Gita_Sanskrit.pdf"
ia_get "bhagavad_gita_202004" \
  "Bhagavad Gita.pdf" "$D/Bhagavad_Gita_Sanskrit_Gorakhpur.pdf"

# ── UPANISHADS ───────────────────────────────────────────────────────────────
log "── Upanishads Sanskrit"
D="$BASE/upanishadic"
ia_get "Rigvedcollection" \
  "The Taittariya And Aittareya Upanishads Vo.pdf" "$D/Taittiriya_Aitareya_Upanishads.pdf"
ia_get "Rigvedcollection" \
  "Kaushitaki Brahmana Upanishad.pdf" "$D/Kaushitaki_Upanishad.pdf"
ia_get "Rigvedcollection" \
  "Kaushitaki-Brahmana-Upanishad_Complete.pdf" "$D/Kaushitaki_Upanishad_Complete.pdf"
# Principal Upanishads — various archive identifiers
ia_get "108upanishads" "108 Upanishads.pdf" \
  "$D/108_Upanishads.pdf" || true
ia_get "upanishads_82_75" "upanishads.pdf" \
  "$D/Upanishads_Sanskrit.pdf" || true

# ── AVESTAN ──────────────────────────────────────────────────────────────────
log "── Avesta / Gathas (Avestan)"
D="$BASE/avestan"
ia_get "complete-SBE-avesta-three-volumes-in-one" \
  "The Zend Avesta - translated by James Darmesteter.pdf" \
  "$D/Zend_Avesta_Darmesteter_complete.pdf"
ia_get "Insler1975TheGathasOfZarathustra1975" \
  "Insler1975The Gathas of Zarathustra1975.pdf" \
  "$D/Gathas_Insler_1975_critical.pdf"
ia_get "gthaszarathustr00unkngoog" \
  "gthaszarathustr00unkngoog.pdf" \
  "$D/Gathas_Mills_metre_and_rhythm.pdf"
ia_get "PizziAvesta" \
  "PizziAvesta.pdf" \
  "$D/Avesta_Pizzi_Italian.pdf"

# ── MESOPOTAMIAN: Gilgamesh ──────────────────────────────────────────────────
log "── Epic of Gilgamesh (Akkadian cuneiform + transliteration)"
D="$BASE/mesopotamian/gilgamesh"
# Standard Babylonian edition with cuneiform text, transliteration, glossary
ia_get "standardbabyloni0000unse" \
  "standardbabyloni0000unse.pdf" \
  "$D/Gilgamesh_Standard_Babylonian_cuneiform_transliteration.pdf"
ia_get "thompson-1928-gilgamesh" \
  "Thompson_1928_Gilgamesh.pdf" \
  "$D/Gilgamesh_Thompson_1928_cuneiform.pdf"

# ── MESOPOTAMIAN: Enuma Elish ────────────────────────────────────────────────
log "── Enuma Elish (Akkadian)"
D="$BASE/mesopotamian/enuma_elish"
ia_get "enuma-elish" \
  "Enuma Elish El poema de la creacion.pdf" \
  "$D/Enuma_Elish_Spanish_with_Akkadian.pdf" || \
ia_get "xsited-R5btTPN-NmM" \
  "Enuma Elish The Babylonian Epic of Creation.pdf" \
  "$D/Enuma_Elish.pdf" || true

# ── EGYPTIAN: Book of the Dead ───────────────────────────────────────────────
log "── Egyptian Book of the Dead"
D="$BASE/egyptian"
ia_get "egyptianbookofth00budguoft" \
  "egyptianbookofth00budguoft.pdf" \
  "$D/Book_of_Dead_Budge_1895.pdf" || \
ia_get "b29978250" \
  "b29978250.pdf" \
  "$D/Book_of_Dead_Budge.pdf" || true
# Pyramid Texts
ia_get "pyramidtexts00unse" \
  "pyramidtexts00unse.pdf" \
  "$D/Pyramid_Texts_Faulkner.pdf" || true

# ── HEBREW BIBLE (Tanakh in Biblical Hebrew) ─────────────────────────────────
log "── Hebrew Bible / Tanakh (Biblical Hebrew)"
D="$BASE/hebrew"
ia_get "Hebrew_HTML_Bible_with_cantillation_marks-mechon_mamre_org" \
  "ct005.zip" "$D/Tanakh_Hebrew_cantillation_mechon_mamre.zip"

# ── GREEK NEW TESTAMENT ──────────────────────────────────────────────────────
log "── Greek New Testament"
D="$BASE/greek"
ia_get "RP2005KoineGreekNTinByzantineTextform" \
  "The_New_Testament_In_The_Original_Greek.pdf" \
  "$D/GNT_Byzantine_Robinson_Pierpont_2005.pdf"

# ── TAO TE CHING (Classical Chinese) ─────────────────────────────────────────
log "── Tao Te Ching (Classical Chinese)"
D="$BASE/chinese"
ia_get "laozi_tao-te-ching" \
  "laozi_tao-te-ching_james-legge.pdf" \
  "$D/Tao_Te_Ching_Legge_Chinese_English.pdf"
ia_get "laotzestaotehkin00laoz" \
  "laotzestaotehkin00laoz.pdf" \
  "$D/Tao_Te_Ching_Carus_Chinese_English.pdf"

# ── BOOK OF ENOCH (Ethiopic Ge'ez) ───────────────────────────────────────────
log "── Book of Enoch (Ethiopic / Ge'ez)"
D="$BASE/enochic"
ia_get "ethiopicversiono00charuoft" \
  "ethiopicversiono00charuoft.pdf" \
  "$D/Enoch_Charles_Ethiopic_critical_edition_1906.pdf"
ia_get "bookofenochor1en00char" \
  "bookofenochor1en00char.pdf" \
  "$D/Enoch_Charles_1912.pdf"
ia_get "bookenochtransl00schogoog" \
  "bookenochtransl00schogoog.pdf" \
  "$D/Enoch_Schodde_1882_Ethiopic.pdf"

# ── CORPUS HERMETICUM (Greek) ─────────────────────────────────────────────────
log "── Corpus Hermeticum (Greek)"
D="$BASE/hermetic"
ia_get "pdfy-jcWLRBnyXg-DUcMH" \
  "The Corpus Hermeticum.pdf" \
  "$D/Corpus_Hermeticum_Mead.pdf"
ia_get "ScottHermeticaVolOne" \
  "ScottHermeticaVolOne_text.pdf" \
  "$D/Hermetica_Scott_Vol1_Greek_apparatus.pdf"

# ── DEAD SEA SCROLLS ──────────────────────────────────────────────────────────
log "── Dead Sea Scrolls"
D="$BASE/enochic/dss"
ia_get "the-dead-sea-scrolls-study-edition" \
  "the-dead-sea-scrolls-study-edition.pdf" \
  "$D/DSS_Study_Edition.pdf" || \
ia_get "Dead_Sea_Scrolls_Complete" \
  "Dead_Sea_Scrolls_Complete.pdf" \
  "$D/DSS_Complete.pdf" || true

# ── AMERICAS: Maya — Popol Vuh (K'iche') ─────────────────────────────────────
log "── Popol Vuh (K'iche' Maya)"
D="$BASE/americas/maya"
ia_get "popol-vuh-sacred-book-of-the-quiche-maya-people-translated-and-commentary-by-all" \
  "Popol Vuh - Sacred Book of The Quiche' Maya People Translated and Commentary by Allen J. Christenson 2007    .pdf" \
  "$D/Popol_Vuh_Christenson_2007_Kiche_Maya.pdf"
ia_get "popolvuhmayanboo0000unse" \
  "popolvuhmayanboo0000unse.pdf" \
  "$D/Popol_Vuh_Tedlock_Kiche.pdf"

# ── AMERICAS: Aztec/Mexica — Florentine Codex (Nahuatl) ──────────────────────
log "── Florentine Codex (Nahuatl — Sahagún)"
D="$BASE/americas/nahuatl"
ia_get "generalhistoryof0000bern" \
  "generalhistoryof0000bern.pdf" \
  "$D/Florentine_Codex_Nahuatl_Sahagun_complete.pdf" || true
ia_get "historymythology0000unse" \
  "historymythology0000unse.pdf" \
  "$D/Codex_Chimalpopoca_Legend_of_Suns_Nahuatl.pdf"

# ── AMERICAS: Inca/Quechua — Huarochirí Manuscript ───────────────────────────
log "── Huarochirí Manuscript (Quechua)"
D="$BASE/americas/quechua"
ia_get "huarochirimanusc0000unse" \
  "huarochirimanusc0000unse.pdf" \
  "$D/Huarochiri_Manuscript_Quechua_Salomon.pdf"
ia_get "ManuscritoDeHuarochiriJMArguedasCompleto" \
  "Manuscrito-de-Huarochiri-J-M-Arguedas_completo.pdf" \
  "$D/Manuscrito_Huarochiri_Arguedas_Quechua.pdf"

# ── AMERICAS: Navajo/Diné — Diné Bahane' (creation) ──────────────────────────
log "── Diné Bahane' — Navajo Creation (Navajo/Diné)"
D="$BASE/americas/navajo"
ia_get "dinebahanenav00zolb" \
  "dinebahanenav00zolb.pdf" \
  "$D/Dine_Bahane_Navajo_Creation_Zolbrod.pdf"
ia_get "dnoriginmyth00obry" \
  "dnoriginmyth00obry.pdf" \
  "$D/Dine_Origin_Myths_OBryan_1956.pdf"
ia_get "in.ernet.dli.2015.89349" \
  "2015.89349.Navajo-Creation-Myth-The-Story-Of-The-Emergence.pdf" \
  "$D/Navajo_Creation_Myth_Emergence_Klah_1942.pdf"

# ── AFRICA: Ethiopia — Kebra Nagast (Ge'ez) ──────────────────────────────────
log "── Kebra Nagast (Ge'ez / Ethiopic)"
D="$BASE/africa/ethiopic"
ia_get "queenofshebahero00kebr" \
  "queenofshebahero00kebr.pdf" \
  "$D/Kebra_Nagast_Budge_Geez_English.pdf"
ia_get "kebranagast" \
  "Kebra Nagast.pdf" \
  "$D/Kebra_Nagast_full.pdf"
ia_get "queenofshebahero0000unse" \
  "queenofshebahero0000unse.pdf" \
  "$D/Kebra_Nagast_Wallis_Budge_1922.pdf"

# ── AFRICA: Yoruba — Odù Ifá corpus ──────────────────────────────────────────
log "── Odù Ifá Corpus (Yoruba)"
D="$BASE/africa/yoruba"
ia_get "sixteen-great-poems-of-ifa-wande-abimbola" \
  "Sixteen great poems of Ifá (Wande Abimbola)_text.pdf" \
  "$D/Ifa_Sixteen_Great_Poems_Abimbola_Yoruba.pdf"
ia_get "ifadivinationcom0000basc" \
  "ifadivinationcom0000basc.pdf" \
  "$D/Ifa_Divination_Bascom_Yoruba.pdf"

# ══════════════════════════════════════════════════════════════════════════════
# MANDAEAN
# ══════════════════════════════════════════════════════════════════════════════
log "── Ginza Rabba / Ginza Rba (Mandaic — Eastern Aramaic)"
D="$BASE/mandaean"
ia_get "storyofcrestionginzarba" \
  "U591390.pdf" \
  "$D/Ginza_Rba_creation_Mandaic.pdf"
ia_get "ginza-lidzbarski-mark-ram-al-sabiry.translated-2" \
  "Ginza_Lidzbarski_Mark-Ram_Al_Sabiry.translated (2).pdf" \
  "$D/Ginza_Rabba_Lidzbarski_full.pdf"
ia_get "mandaean-hymns-and-psalms.-prayers-to-the-divine-lightworld" \
  "Mandaean Hymns and Psalms. Prayers to the Divine Lightworld_text.pdf" \
  "$D/Mandaean_Hymns_Psalms_Drower.pdf"

# ══════════════════════════════════════════════════════════════════════════════
# YAZIDI
# ══════════════════════════════════════════════════════════════════════════════
log "── Kitab al-Jilwa + Mishefa Reş (Yazidi — Kurmanji Kurdish)"
D="$BASE/yazidi"
ia_get "kitab-al-jilwah-book-of-revelation" \
  "Aljiwah.pdf" \
  "$D/Kitab_al_Jilwa_Book_of_Illumination.pdf"
ia_get "yazidi-black-book" \
  "Yezidi_Black_Book.pdf" \
  "$D/Mishefa_Res_Black_Book.pdf"
ia_get "mishefa-res-cilwe" \
  "Mishefa Reş, Cilwe.pdf" \
  "$D/Mishefa_Res_Cilwe_Kurdish.pdf"

# ══════════════════════════════════════════════════════════════════════════════
# GNOSTIC / NAG HAMMADI (Coptic)
# ══════════════════════════════════════════════════════════════════════════════
log "── Nag Hammadi Codices — Complete Coptic Gnostic Library (5 vols)"
D="$BASE/gnostic/nag_hammadi"
for vol in 1 2 3 4 5; do
  ia_get "the-coptic-gnostic-library.-a-complete-edition-of-the-nag-hammadi-codices-5-vols." \
    "The Coptic Gnostic Library. A Complete Edition of the Nag Hammadi Codices (vol ${vol}).pdf" \
    "$D/Nag_Hammadi_Coptic_Gnostic_Library_vol${vol}.pdf"
done
ia_get "kephalaiaofteach0000unse" \
  "kephalaiaofteach0000unse.pdf" \
  "$D/Kephalaia_Mani_Coptic.pdf"

# ══════════════════════════════════════════════════════════════════════════════
# MANICHAEAN (Middle Persian / Parthian / Coptic)
# ══════════════════════════════════════════════════════════════════════════════
log "── Manichaean Texts (Middle Persian + Parthian + Coptic)"
D="$BASE/manichaean"
ia_get "manichaeanlitera0000asmu" \
  "manichaeanlitera0000asmu.pdf" \
  "$D/Manichaean_Literature_Asmussen_MiddlePersian_Parthian.pdf"
ia_get "boyce-2021-reader-word-list" \
  "Boyce_2021_Reader_Word-List.pdf" \
  "$D/Manichaean_MiddlePersian_Parthian_Boyce_Reader.pdf"

# ══════════════════════════════════════════════════════════════════════════════
# NORSE / GERMANIC (Old Norse)
# ══════════════════════════════════════════════════════════════════════════════
log "── Poetic Edda (Old Norse — dual language)"
D="$BASE/norse"
ia_get "c13b8011-9f08-491b-a334-650db131a4e3" \
  "c13b8011-9f08-491b-a334-650db131a4e3.pdf" \
  "$D/Poetic_Edda_OldNorse_English_Pettit.pdf"
ia_get "TheElderOrPoeticEdda" \
  "The_Elder_or_Poetic_Edda_text.pdf" \
  "$D/Elder_Poetic_Edda_Bray.pdf"

# ══════════════════════════════════════════════════════════════════════════════
# SHINTO / JAPANESE (Classical Japanese / Old Japanese)
# ══════════════════════════════════════════════════════════════════════════════
log "── Kojiki + Nihon Shoki (Classical Japanese — Shinto)"
D="$BASE/shinto"
ia_get "kojiki0000unse" \
  "kojiki0000unse.pdf" \
  "$D/Kojiki_Chamberlain_classical_Japanese.pdf"

# ══════════════════════════════════════════════════════════════════════════════
# UGARITIC / CANAANITE (Ugaritic cuneiform alphabetic)
# ══════════════════════════════════════════════════════════════════════════════
log "── Baal Cycle + KTU (Ugaritic cuneiform alphabetic)"
D="$BASE/ugaritic"
ia_get "ugariticbaalcycl0001unse" \
  "ugariticbaalcycl0001unse.pdf" \
  "$D/Baal_Cycle_Ugaritic_Smith_critical_edition.pdf"
ia_get "cuneiformalphabe0008unse" \
  "cuneiformalphabe0008unse.pdf" \
  "$D/KTU_Cuneiform_Alphabetic_Texts_Ugarit_complete.pdf"

# ══════════════════════════════════════════════════════════════════════════════
# GREEK MYSTERY / ORPHIC (Ancient Greek)
# ══════════════════════════════════════════════════════════════════════════════
log "── Orphic Hymns + Homeric Hymns (Ancient Greek)"
D="$BASE/greek/orphic"
ia_get "orphicaproclihy00callgoog" \
  "orphicaproclihy00callgoog.pdf" \
  "$D/Orphica_Procli_Hymni_Callimachus_Greek.pdf"
ia_get "isbn_9780891301196" \
  "isbn_9780891301196.pdf" \
  "$D/Orphic_Hymns_Greek_text_translation_Athanassakis.pdf"

# ══════════════════════════════════════════════════════════════════════════════
# JAIN AGAMAS (Ardhamagadhi Prakrit)
# ══════════════════════════════════════════════════════════════════════════════
log "── Jain Agamas — Anga Sutras (Ardhamagadhi Prakrit)"
D="$BASE/jain"
# Primary Angas (A-01 through A-11) — the 11 surviving canonical Angas
for anga in "A-01-01" "A-01-02" "A-03-01" "A-04" "A-05-01" "A-06-01" "A-07" "A-08" "A-10" "A-11"; do
  ia_get "u-08-u-09-u-10-u-11-u-12-2_202210" \
    "nirgrantha/Illustrated Agam Series/1-aṅga/${anga}.pdf" \
    "$D/Jain_Agama_Anga_${anga//\//_}.pdf" || true
  sleep 0.5
done
# Mula Sutras (M-01 through M-04)
for mula in "M-01" "M-02" "M-03" "M-04-01"; do
  ia_get "u-08-u-09-u-10-u-11-u-12-2_202210" \
    "nirgrantha/Illustrated Agam Series/3-mūla/${mula}.pdf" \
    "$D/Jain_Agama_Mula_${mula}.pdf" || true
  sleep 0.5
done

# ══════════════════════════════════════════════════════════════════════════════
# BUDDHIST PALI TIPITAKA (Pali)
# ══════════════════════════════════════════════════════════════════════════════
log "── Pali Tipitaka — complete (Roman script, Pali Text Society)"
D="$BASE/buddhist"
# Full Pali Tipitaka zip (~2.8 GB) — comment out if storage is a concern
ia_get "sirimangalo-buddhadust-Tipitaka" \
  "sirimangalo-buddhadust-TipitakaPALI.zip" \
  "$D/Tipitaka_complete_Pali_Roman_script.zip"

# ══════════════════════════════════════════════════════════════════════════════
# ADDITIONAL AFRICAN TRADITIONS
# ══════════════════════════════════════════════════════════════════════════════
log "── Books of Chilam Balam (Yucatec Maya)"
D="$BASE/americas/maya"
ia_get "bookofchilambala00edmo" \
  "bookofchilambala00edmo.pdf" \
  "$D/Books_of_Chilam_Balam_Yucatec_Maya.pdf" || true

log "── Sundiata Epic (Mande oral tradition — Mali)"
D="$BASE/africa/mande"
ia_get "sundiataepicoldm0000nian" \
  "sundiataepicoldm0000nian.pdf" \
  "$D/Sundiata_Epic_Niane_Mande.pdf" || true

# ══════════════════════════════════════════════════════════════════════════════
# HITTITE / ANATOLIAN (Hittite cuneiform)
# ══════════════════════════════════════════════════════════════════════════════
log "── Hittite Kumarbi Cycle + Hittite Myths (cuneiform)"
D="$BASE/hittite"
ia_get "hittitemythsepics0000hoff" \
  "hittitemythsepics0000hoff.pdf" \
  "$D/Hittite_Myths_Epics_Rituals_Hoffner.pdf" || true

# ══════════════════════════════════════════════════════════════════════════════
# SIBYLLINE ORACLES (Greek)
# ══════════════════════════════════════════════════════════════════════════════
log "── Sibylline Oracles (Ancient Greek)"
D="$BASE/greek/sibylline"
ia_get "oracula-sibyllina" \
  "oracula-sibyllina.pdf" \
  "$D/Sibylline_Oracles_Greek.pdf" || \
ia_get "sibyllineoracula00alekgoog" \
  "sibyllineoracula00alekgoog.pdf" \
  "$D/Sibylline_Oracles_Greek_Alexandre.pdf" || true

# ── SUMMARY ───────────────────────────────────────────────────────────────────
log ""
log "=== Done. Errors: $ERRORS ==="
echo ""
echo "Files downloaded:"
find "$BASE" -type f \( -name "*.pdf" -o -name "*.epub" -o -name "*.zip" \) | sort | while read -r f; do
  sz=$(du -sh "$f" 2>/dev/null | cut -f1)
  printf "  %6s  %s\n" "$sz" "${f#$BASE/}"
done
[[ $ERRORS -gt 0 ]] && exit 1 || exit 0
