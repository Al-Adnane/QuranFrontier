"""Christian Principles — Gospel ethics, Patristic theology, and Scholastic thought.

Source: New Testament (Gospels, Epistles), Patristic writings (Augustine, Origen),
        Scholastic theology (Thomas Aquinas, Summa Theologiae), Social teaching
        encyclicals (Rerum Novarum, Laudato Si').
"""
from typing import Dict, List, Any


class ChristianPrinciples:
    """Christian ethical and philosophical principles from Scripture and tradition."""

    tradition = "christian"
    source_text = "New Testament, Summa Theologiae (Aquinas), Patristic writings, Papal encyclicals"
    primary_scholars = ["Thomas Aquinas", "Augustine of Hippo", "John Chrysostom", "Francis of Assisi"]

    PRINCIPLES: Dict[str, List[Dict]] = {
        "ethics": [
            {
                "name": "Agape (Unconditional Love)",
                "description": "Love of God and neighbor as the supreme commandment; agape is selfless, unconditional love distinct from eros.",
                "source": "Matthew 22:36-40; 1 Corinthians 13; John 3:16",
                "domain": "ethics",
            },
            {
                "name": "Golden Rule",
                "description": "Do unto others as you would have them do unto you — positive formulation of reciprocal ethics.",
                "source": "Matthew 7:12; Luke 6:31",
                "domain": "ethics",
            },
            {
                "name": "Cardinal and Theological Virtues",
                "description": "Four cardinal virtues (prudence, justice, fortitude, temperance) plus three theological virtues (faith, hope, charity) as moral framework.",
                "source": "Plato via Aquinas; 1 Corinthians 13:13; Summa Theologiae II-II",
                "domain": "ethics",
            },
            {
                "name": "Natural Law",
                "description": "Moral law accessible through reason, written on human hearts — basis of universal ethics beyond revelation.",
                "source": "Romans 2:14-15; Thomas Aquinas, Summa Theologiae I-II Q.91",
                "domain": "ethics",
            },
            {
                "name": "Preferential Option for the Poor",
                "description": "God's special concern for the marginalized; disciples obligated to serve the least among society.",
                "source": "Matthew 25:31-46; Luke 4:18; Gutiérrez, A Theology of Liberation",
                "domain": "ethics",
            },
        ],
        "medicine": [
            {
                "name": "Sanctity of Human Life",
                "description": "Every human life has intrinsic value from conception to natural death, created in imago Dei.",
                "source": "Genesis 1:26-27; Evangelium Vitae (John Paul II, 1995)",
                "domain": "medicine",
            },
            {
                "name": "Principle of Double Effect",
                "description": "Action with two effects (one good, one harmful) is permissible if the harmful effect is unintended and not the means to the good.",
                "source": "Thomas Aquinas, Summa Theologiae II-II Q.64 a.7",
                "domain": "medicine",
            },
            {
                "name": "Corporal Works of Mercy",
                "description": "Healing the sick as a religious duty: feed the hungry, give drink to the thirsty, clothe the naked, shelter the homeless, visit the sick and imprisoned.",
                "source": "Matthew 25:35-36; Catholic Catechism 2447",
                "domain": "medicine",
            },
        ],
        "ecology": [
            {
                "name": "Stewardship of Creation",
                "description": "Dominion (Genesis 1:28) reinterpreted as responsible stewardship — humans are caretakers, not owners, of creation.",
                "source": "Genesis 2:15; Laudato Si' (Pope Francis, 2015)",
                "domain": "ecology",
            },
            {
                "name": "Integral Ecology",
                "description": "Environmental crisis and social crisis are inseparable; care for the earth is inseparable from care for the poor.",
                "source": "Laudato Si' §49 (Pope Francis, 2015)",
                "domain": "ecology",
            },
            {
                "name": "Franciscan Tradition",
                "description": "Francis of Assisi's Canticle of the Creatures: kinship with all created beings — sun, moon, wind, water, earth.",
                "source": "Francis of Assisi, Canticle of the Creatures (c.1225)",
                "domain": "ecology",
            },
        ],
        "justice": [
            {
                "name": "Distributive Justice",
                "description": "Society must distribute goods, burdens, and opportunities fairly based on need and contribution.",
                "source": "Rerum Novarum (Leo XIII, 1891); Aquinas, Summa Theologiae II-II Q.61",
                "domain": "justice",
            },
            {
                "name": "Restorative Justice",
                "description": "Punishment's goal is restoration and reconciliation, not merely retribution — rooted in the Sermon on the Mount.",
                "source": "Matthew 5:38-45; Luke 15 (Prodigal Son parable)",
                "domain": "justice",
            },
            {
                "name": "Subsidiarity",
                "description": "Social problems should be addressed at the lowest possible level; higher authorities should support, not supplant, lower ones.",
                "source": "Quadragesimo Anno (Pius XI, 1931); CCC 1883",
                "domain": "justice",
            },
        ],
        "science": [
            {
                "name": "Logos Theology",
                "description": "Divine reason (Logos) underlies the rational order of creation — Christianity's philosophical basis for natural science.",
                "source": "John 1:1-3; Justin Martyr, Second Apology",
                "domain": "science",
            },
            {
                "name": "Fides et Ratio",
                "description": "Faith and reason are complementary paths to truth; theology and philosophy/science do not contradict.",
                "source": "Fides et Ratio (John Paul II, 1998); Augustine, De Ordine",
                "domain": "science",
            },
            {
                "name": "University Tradition",
                "description": "Medieval Christian universities (Bologna 1088, Oxford 1096, Paris 1150) institutionalized integration of theology with natural philosophy.",
                "source": "Historical record; Haskins, The Rise of Universities (1923)",
                "domain": "science",
            },
        ],
        "finance": [
            {
                "name": "Prohibition of Usury",
                "description": "Early Church prohibited lending at interest; Aquinas argued money is sterile and cannot breed; later evolved with capitalism.",
                "source": "Luke 6:34-35; Aquinas, Summa Theologiae II-II Q.78; Council of Nicaea 325",
                "domain": "finance",
            },
            {
                "name": "Just Price",
                "description": "Merchants must charge fair market prices; deception and price gouging are sinful.",
                "source": "Aquinas, Summa Theologiae II-II Q.77",
                "domain": "finance",
            },
        ],
    }

    def get_principles(self, domain: str = "ethics") -> List[Dict]:
        """Get principles for a specific domain."""
        return self.PRINCIPLES.get(domain, self.PRINCIPLES.get("ethics", []))

    def compare_with_islamic(self, principle_name: str) -> Dict[str, Any]:
        """Compare a named principle with its Islamic equivalent."""
        comparisons = {
            "usury_prohibition": {
                "parallel": "Both traditions historically prohibited interest lending as exploitative.",
                "divergent": "Christianity largely abandoned usury prohibition by 16th-17th century; Islam maintains riba prohibition to present day.",
                "unique_islamic": "Comprehensive fiqh literature on riba al-fadl and riba al-nasi'ah; modern Islamic finance industry (~$3 trillion).",
                "unique_tradition": "Natural law basis (Aquinas: money is sterile); canon law prohibition; eventual accommodation via Protestant ethics.",
                "convergence": "Both originated from concern that interest exploits the poor and corrupts social bonds.",
            },
            "agape": {
                "parallel": "Islamic rahma (mercy/compassion) and mahabbah (love) closely parallel agape as selfless divine love extended to creation.",
                "divergent": "Christianity centers redemption narrative on divine self-sacrifice (Incarnation); Islam emphasizes divine mercy without incarnation.",
                "unique_islamic": "Ar-Rahman, Ar-Rahim as first divine names invoked; 99 Names of Allah; hadith on rahma exceeding all other qualities.",
                "unique_tradition": "Trinitarian love as inner-divine relationship; Incarnation as ultimate expression of agape; sacramental grace.",
                "convergence": "Both traditions root ethical obligation in divine love and command love of neighbor as fundamental duty.",
            },
            "natural_law": {
                "parallel": "Islamic fitra (innate human nature) parallels natural law — both posit a moral knowledge accessible to all humans.",
                "divergent": "Islamic ethics also relies on revealed law (shari'ah) as its primary source; natural law is secondary.",
                "unique_islamic": "Maqasid al-shari'ah (objectives of Islamic law) as rationalized ethical framework; usul al-fiqh methodology.",
                "unique_tradition": "Thomistic natural law as a developed philosophical system; basis of Catholic social teaching and human rights discourse.",
                "convergence": "Both traditions hold that reason can access moral truth and that ethics is not purely arbitrary.",
            },
        }
        return comparisons.get(
            principle_name,
            {
                "parallel": "Both traditions are Abrahamic, emphasize monotheism, divine accountability, and ethical responsibility.",
                "divergent": "Christology (Trinity, Incarnation) is the major divergence; Islam regards tawhid as incompatible with Trinity.",
                "unique_islamic": "Finality of prophethood (khatam al-nabiyyin); Quran as unchanged divine speech; detailed shari'ah.",
                "unique_tradition": "Incarnation; sacramental theology; papal teaching authority; natural law tradition.",
                "convergence": "Shared reverence for Abraham, Moses, Jesus; emphasis on prayer, charity, moral living.",
            },
        )

    def get_all_domains(self) -> List[str]:
        """Return list of available domains."""
        return list(self.PRINCIPLES.keys())
