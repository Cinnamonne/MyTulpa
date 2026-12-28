MATERIALS = [
    {
        "category": "Astronomia",
        "title": "Planety poza Układem Słonecznym",
        "description": "Poznaj egzoplanety i dowiedz się, jak różnorodne mogą być inne światy.",
        "summary": 'Egzoplanety to planety znajdujące się poza Układem Słonecznym. NASA opisuje zarówno skaliste światy, jak i olbrzymy gazowe. Niektóre krążą wokół dwóch gwiazd, a inne przemierzają galaktykę bez gwiazdy macierzystej.',
        "source": "NASA",
        "url": "https://science.nasa.gov/exoplanets/what-is-an-exoplanet/"
    },
    {
        "category": "Filozofia",
        "title": "Czym jest stoicyzm?",
        "description": "Poznaj podstawowe założenia filozofii stoickiej i jej historię.",
        "summary": 'Stoicyzm to szkoła filozoficzna powstała w starożytnej Grecji. Łączy refleksję nad światem, rozumowaniem i etyką. Stoicy uznawali rozwijanie cnót i rozumne postępowanie za podstawę dobrego życia.',
        "source": "Stanford Encyclopedia of Philosophy",
        "url": "https://plato.stanford.edu/entries/stoicism/"
    },
    {
        "category": "Biologia",
        "title": "Jak działa DNA?",
        "description": "Dowiedz się, w jaki sposób DNA przechowuje informację genetyczną.",
        "summary": 'DNA przechowuje informację potrzebną do rozwoju i funkcjonowania organizmu. Ma strukturę podwójnej helisy złożonej z dwóch nici. Kolejność czterech zasad azotowych zapisuje informacje, które mogą służyć do wytwarzania białek i RNA.',
        "source": "NHGRI",
        "url": "https://www.genome.gov/genetics-glossary/Deoxyribonucleic-Acid-DNA"
    },
    {
        "category": "Psychologia",
        "title": "Jak długo powstaje nawyk?",
        "description": "Poznaj wyniki badań dotyczących czasu potrzebnego na wykształcenie nawyków.",
        "summary": 'Przegląd 20 badań z udziałem 2601 osób pokazuje, że wykształcenie nawyku wymaga czasu. W badaniach podających medianę wynosiła ona 59–66 dni, ale czas znacznie różnił się między osobami. Regularność i samodzielny wybór nawyku mogą sprzyjać jego utrwaleniu.',
        "source": "Healthcare, 2024",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11641623/"
    },
    {
        "category": "Sztuczna inteligencja",
        "title": "Czym jest uczenie maszynowe?",
        "description": "Dowiedz się, w jaki sposób systemy komputerowe uczą się na podstawie danych.",
        "summary": 'Uczenie maszynowe polega na tworzeniu systemów komputerowych, które wykorzystują dane do uczenia się i dostosowywania swojego działania. Celem jest poprawa trafności wyników na podstawie dostępnych danych.',
        "source": "NIST",
        "url": "https://csrc.nist.gov/glossary/term/machine_learning"
    }
]


def get_personalized_materials(interests):
    return [material for material in MATERIALS if material["category"] in interests]


def get_other_materials(interests):
    return [material for material in MATERIALS if material["category"] not in interests]
