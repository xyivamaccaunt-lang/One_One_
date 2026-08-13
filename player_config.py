# player_config.py

PLAYERS_INIT_DATA = [
    # Компании
    {
        "id": "p1",
        "name": "TechCorp",
        "type": "company",
        "description": "Крупная IT-компания, разработчик платформ для госсектора",
        "hq": "Москва",
        "website": "https://techcorp.example",
        "founded_year": 2010,
        "employees": 1200,
        "revenue": 450000000.0
    },
    {
        "id": "p5",
        "name": "DataFlow Labs",
        "type": "company",
        "description": "Компания по обработке больших данных и машинному обучению",
        "hq": "Москва",
        "website": "https://dataflow.example",
        "founded_year": 2018,
        "employees": 45,
        "revenue": 2000000.0
    },
    {
        "id": "p6",
        "name": "CloudNet Solutions",
        "type": "company",
        "description": "Облачные решения и инфраструктура",
        "hq": "Санкт-Петербург",
        "website": "https://cloudnet.example",
        "founded_year": 2015,
        "employees": 200,
        "revenue": 15000000.0
    },
    {
        "id": "p7",
        "name": "AI Innovations",
        "type": "company",
        "description": "Инновации в области искусственного интеллекта",
        "hq": "Москва",
        "website": "https://ai-innovations.example",
        "founded_year": 2020,
        "employees": 30,
        "revenue": 500000.0
    },
    # Государство
    {
        "id": "p2",
        "name": "GovAgency",
        "type": "gov",
        "description": "Государственное агентство по цифровизации",
        "hq": "Москва",
        "website": "https://gov.example",
        "founded_year": 2005,
        "employees": 350,
        "revenue": None
    },
    # Организация
    {
        "id": "p3",
        "name": "ConsultGroup",
        "type": "org",
        "description": "Консалтинговая группа, стратегические проекты",
        "hq": "Санкт-Петербург",
        "website": "https://consult.example",
        "founded_year": 2015,
        "employees": 80,
        "revenue": None
    },
    # Физлицо
    {
        "id": "p4",
        "name": "Alex Ivanov",
        "type": "person",
        "description": "Независимый эксперт по архитектуре систем",
        "hq": None,
        "website": None,
        "founded_year": None,
        "employees": None,
        "revenue": None
    },
    # Консорциум
    {
        "id": "p8",
        "name": "Digital Russia Consortium",
        "type": "consortium",
        "description": "Консорциум по развитию цифровых технологий",
        "hq": "Москва",
        "website": "https://digital-consortium.example",
        "founded_year": 2021,
        "employees": 50,
        "revenue": None
    },
]

LINKS_INIT_DATA = [
    # Владение
    {
        "id": "l1",
        "source_id": "p1",
        "target_id": "p5",
        "type": "ownership",
        "strength": 0.9,
        "description": "TechCorp владеет 75% DataFlow Labs",
        "start_date": "2020-01-01",
        "end_date": None
    },
    # Партнёрство
    {
        "id": "l2",
        "source_id": "p1",
        "target_id": "p3",
        "type": "partnership",
        "strength": 0.6,
        "description": "Стратегическое партнёрство по госпроектам",
        "start_date": "2022-03-10",
        "end_date": None
    },
    {
        "id": "l3",
        "source_id": "p5",
        "target_id": "p7",
        "type": "partnership",
        "strength": 0.8,
        "description": "Партнёрство в разработке AI-решений",
        "start_date": "2023-06-01",
        "end_date": None
    },
    # Поставки
    {
        "id": "l4",
        "source_id": "p6",
        "target_id": "p1",
        "type": "supply",
        "strength": 0.7,
        "description": "Поставка облачной инфраструктуры",
        "start_date": "2021-09-01",
        "end_date": "2024-12-31"
    },
    # Конкуренция
    {
        "id": "l5",
        "source_id": "p1",
        "target_id": "p7",
        "type": "competition",
        "strength": 0.4,
        "description": "Конкуренция на рынке AI-решений",
        "start_date": "2022-01-01",
        "end_date": None
    },
    # Дочерняя компания
    {
        "id": "l6",
        "source_id": "p1",
        "target_id": "p6",
        "type": "subsidiary",
        "strength": 0.8,
        "description": "CloudNet Solutions — дочерняя компания TechCorp",
        "start_date": "2019-01-01",
        "end_date": None
    },
    # Совместное предприятие
    {
        "id": "l7",
        "source_id": "p8",
        "target_id": "p1",
        "type": "jv",
        "strength": 0.7,
        "description": "Совместное предприятие по цифровизации",
        "start_date": "2022-06-01",
        "end_date": None
    },
    # Инвестиция
    {
        "id": "l8",
        "source_id": "p3",
        "target_id": "p7",
        "type": "investment",
        "strength": 0.5,
        "description": "Инвестиции в AI Innovations",
        "start_date": "2023-01-15",
        "end_date": None
    },
    # Контракт
    {
        "id": "l9",
        "source_id": "p1",
        "target_id": "p2",
        "type": "contract",
        "strength": 0.8,
        "description": "Госконтракт на разработку платформы",
        "start_date": "2023-01-15",
        "end_date": "2025-12-31"
    },
    # Консалтинг (other)
    {
        "id": "l10",
        "source_id": "p3",
        "target_id": "p4",
        "type": "other",
        "strength": 0.7,
        "description": "Консалтинговые услуги для ConsultGroup",
        "start_date": "2024-02-01",
        "end_date": None
    },
    # Надзор (other)
    {
        "id": "l11",
        "source_id": "p2",
        "target_id": "p1",
        "type": "other",
        "strength": 0.5,
        "description": "Надзор за исполнением госконтракта",
        "start_date": "2023-01-20",
        "end_date": None
    },
]