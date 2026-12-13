# =============================================================================
#  SETTINGS FOR THE PACKAGING NEWS COLLECTOR
#  This is the only file you normally need to edit.
#
#  Tips for editing:
#   - Every list item is text in "quotes", followed by a comma.
#   - Lines starting with # are notes and are ignored by the program.
#   - Keywords are NOT case sensitive ("Merger" finds "merger" and "MERGER"),
#     EXCEPT keywords written in ALL CAPITALS, like "PET" or "EPR". Those only
#     match capitals, so "PET" finds the plastic but not "pet food".
#   - Keywords match whole words, so "ban" will not match "urban".
# =============================================================================

# How many days back to look for articles.
DAYS_BACK = 14

# How many past days the website keeps in its archive.
ARCHIVE_DAYS = 30

# Time zone used for "today" and "Last updated".
TIMEZONE = "America/New_York"

# How long to remember links for the "New" badge (should be longer than DAYS_BACK).
REMEMBER_LINKS_DAYS = 60

# Folders (relative to this project folder, so the project can be moved anywhere).
SITE_FOLDER = "docs"   # the website; GitHub Pages publishes this folder
DATA_FOLDER = "data"   # the program's memory of links it has already seen

# Politeness and reliability settings.
REQUEST_TIMEOUT_SECONDS = 20
DELAY_BETWEEN_REQUESTS_SECONDS = 1.0
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)

# If a feed summary is shorter than this many characters, the program opens
# the article itself to get the first few sentences.
MIN_SNIPPET_LENGTH = 120
# How many sentences to keep in the snippet, and a hard character limit.
SNIPPET_SENTENCES = 3
SNIPPET_MAX_CHARS = 500
# Upper limit on how many articles get opened per run (keeps runs reasonably fast).
MAX_ARTICLE_FETCHES = 200

# Try to turn Google News links into the publisher's link by following normal
# web redirects. Google currently doesn't redirect this way, so it is off to keep
# runs fast. Google News rows keep a Google link that still opens the article.
RESOLVE_GOOGLE_NEWS_LINKS = False

# Headlines this similar (0 to 1) are treated as the same story and merged.
DUPLICATE_SIMILARITY = 0.75

# -----------------------------------------------------------------------------
#  NEWS FEEDS
#  Format: ("Name shown in the spreadsheet", "feed address")
# -----------------------------------------------------------------------------
FEEDS = [
    ("Packaging Strategies", "https://www.packagingstrategies.com/rss/articles"),
    ("Packaging Strategies (Paperboard/Corrugated/Cartons)", "https://www.packagingstrategies.com/rss/topic/3041"),
    ("Packaging Dive", "https://www.packagingdive.com/feeds/news/"),
    ("Packaging World", "https://www.packworld.com/rss"),
    ("Packaging Europe", "https://www.packagingeurope.com/latest/rss/"),
    ("Packaging Insights", "https://resource-cns.cnsmedia.com/rss/pinews.xml"),
]

# Google News searches. Each one becomes a feed of matching recent articles.
# You can use the same search syntax as the Google News search box.
GOOGLE_NEWS_SEARCHES = [
    '"packaging" acquisition',
    '"packaging" merger',
    '"packaging" tariffs',
    '"paperboard" mill closure',
    '"corrugated" OR "folding carton"',
    '"packaging" plant closure',
    # These two sites have no working RSS feed of their own, so we read
    # them through Google News instead.
    "site:paperage.com",
    "site:packaging-gateway.com",
]

# -----------------------------------------------------------------------------
#  RELEVANCE AND NOISE FILTERS
# -----------------------------------------------------------------------------
# An article is kept only if it mentions one of these words OR any segment
# keyword further down.
RELEVANCE_KEYWORDS = ["packaging", "packager", "packagers", "package maker"]

# Articles whose headline or summary contains any of these are dropped.
EXCLUDE_KEYWORDS = [
    "package holiday",
    "vacation package",
    "travel package",
    "stimulus package",
    "aid package",
    "relief package",
    "spending package",
    "pay package",
    "compensation package",
    "severance package",
    "benefits package",
    "software package",
    "package delivery driver",
    "horoscope",
    "fantasy football",
    "obituary",
    # Market-research "reports" that are mostly ads
    "Forecast to", "CAGR", "market size", "Market to Reach", "List of",
    # Roofing sheets, not packaging
    "corrugated iron", "corrugated tin", "corrugated metal", "corrugated roofing", "shoe insoles",
    # Computer chip "packaging"
    "advanced packaging", "semiconductor", "HBM", "chiplet",
]

# Boilerplate text removed from snippets. These are "regular expressions";
# if unsure, just copy an existing line and change the words.
BOILERPLATE_PATTERNS = [
    r"The post .*? appeared first on .*?\.?$",
    r"This article (originally )?appeared (first )?(in|on) .*$",
    r"Continue reading.*$",
    r"Read more.*$",
    r"\[(…|\.\.\.|&#8230;)\]",
]

# -----------------------------------------------------------------------------
#  NEWS CATEGORIES (an article can get several)
#  Anything that matches none of these is tagged "Other".
#  On the website each article is listed under the FIRST category it matches,
#  in the order below, so put the most specific categories first.
# -----------------------------------------------------------------------------
CATEGORIES = {
    "M&A and deals": [
        "acquires", "acquire", "acquired", "acquiring", "acquisition", "acquisitions",
        "merger", "mergers", "merge", "merges", "to buy", "buys", "bought",
        "divest", "divests", "divestiture", "divestment", "sells business", "sale of",
        "private equity", "stake", "joint venture", "takeover", "deal to", "agrees to sell",
        "spin-off", "spinoff", "spins off", "deal", "deals", "dealmaking", "share purchase agreement",
        "majority stake", "sale", "to take", "acquirer", "buyout",
    ],
    "Disruptions": [
        "tariff", "tariffs", "mill closure", "plant closure", "to close", "will close",
        "closure", "shutdown", "shut down", "shuts down", "layoffs", "layoff", "job cuts",
        "price increase", "price hike", "raises prices", "shortage", "strike", "bankruptcy",
        "Chapter 11", "insolvency", "capacity", "downtime", "curtail", "curtailment",
        "supply chain disruption", "recall", "close", "shutters", "ceases", "receivers",
        "receivership", "moves production", "relocates", "rising costs", "cost pressure", "jobs",
        "job losses",
    ],
    "Financials and earnings": [
        "earnings", "quarterly results", "quarterly", "revenue", "revenues", "guidance",
        "net sales", "profit", "net income", "EBITDA", "fiscal", "dividend", "outlook",
        "first quarter", "second quarter", "third quarter", "fourth quarter", "Q1", "Q2", "Q3", "Q4",
        "sales growth", "profitability", "IPO", "share price", "results", "VC investment",
        "funding round", "raises",
    ],
    "People and facilities": [
        "CEO", "CFO", "COO", "appoints", "appointed", "appointment", "names new",
        "named CEO", "named president", "named chief",
        "president", "chief executive", "retire", "retires", "steps down", "hires",
        "new plant", "new facility", "expansion", "expands", "opens", "opening",
        "groundbreaking", "ribbon cutting", "invests", "investment", "promoted", "vice president",
        "to build", "production plant", "commissions", "commences operations", "starts operations",
        "new production",
    ],
    "Innovation and new products": [
        "launches", "launch", "launched", "unveils", "unveiled", "introduces", "debuts",
        "new material", "patent", "patented", "machine", "machinery", "digital printing",
        "new product", "innovation", "innovative", "prototype", "breakthrough", "develops",
        "new line", "pilot", "develop", "developed", "redesign", "redesigned", "creates",
        "reveals", "introduce", "technology", "AI", "artificial intelligence", "automation",
        "robotics", "3D-printed", "new design", "coating", "barrier", "plastic-free",
        "fiber-based", "fibre-based", "paper-based", "debut",
    ],
    "Regulation and sustainability": [
        "EPR", "extended producer responsibility", "PFAS", "PPWR", "recyclable",
        "recyclability", "recycled content", "recycling", "compostable", "biodegradable",
        "ban", "bans", "banned", "regulation", "regulations", "legislation", "law",
        "sustainability", "sustainable", "circular economy", "circularity", "plastic tax",
        "rules", "reforms", "reform", "lawmakers", "fined", "antitrust", "SB 54", "deposit return",
        "DRS", "reusable", "reuse", "refillable", "refill", "waste", "bioplastic", "bioplastics",
        "bio-based", "PFAS-free", "consultation",
    ],
}

# -----------------------------------------------------------------------------
#  PACKAGING SEGMENTS (an article can get several)
#  Anything that matches none of these is tagged "Other".
# -----------------------------------------------------------------------------
SEGMENTS = {
    "Corrugated": [
        "corrugated", "containerboard", "linerboard", "box plant", "corrugating medium",
        "POP display", "point-of-purchase display", "shelf-ready", "shelf ready",
        "kraft paper", "kraftliner", "testliner", "fluting", "corrugated box", "pizza box",
        "shipping box", "shipping boxes", "boxmaker", "box maker",
    ],
    "Folding carton": [
        "folding carton", "folding cartons", "paperboard", "SBS", "solid bleached sulfate",
        "CRB", "coated recycled board", "CUK", "coated unbleached kraft", "boxboard",
        "cartonboard", "carton board", "FBB", "folding boxboard", "carton", "cartons",
        "paperboard mill",
    ],
    "Rigid/set-up box": [
        "rigid box", "rigid boxes", "set-up box", "setup box", "luxury packaging", "chipboard",
    ],
    "Flexible": [
        "flexible packaging", "pouch", "pouches", "film", "films", "laminate", "laminates",
        "stand-up pouch", "shrink sleeve", "stretch film", "flexibles", "bag", "bags",
        "sachet", "sachets", "wrapper", "wrappers", "mono-material", "barrier film",
    ],
    "Rigid plastic": [
        "PET", "rPET", "HDPE", "bottle", "bottles", "thermoformed", "thermoforming",
        "blister", "rigid plastic", "plastic container", "plastic containers", "caps and closures", "plastic closures",
        "injection molding", "injection moulding", "jar", "jars", "tub", "tubs",
        "rigid packaging", "plastic cups", "caps",
    ],
    "Metal": [
        "aluminum can", "aluminum cans", "aluminium can", "aluminium cans", "beverage can",
        "beverage cans", "steel can", "steel cans", "tinplate", "aerosol", "metal packaging",
        "food can", "food cans", "cans", "aluminum packaging", "aluminium packaging",
        "aluminum pan", "aluminum tray",
    ],
    "Glass": [
        "glass container", "glass containers", "glass bottle", "glass bottles", "vial",
        "vials", "glass packaging", "glassmaker", "glass jar", "glass jars",
    ],
    "Wood/pallets": ["pallet", "pallets", "crate", "crates", "ISPM 15", "ISPM-15"],
    "Industrial/bulk": [
        "IBC", "intermediate bulk container", "FIBC", "drum", "drums", "bulk bag", "bulk bags",
        "industrial packaging", "pail", "pails",
    ],
    "Molded fiber": ["molded fiber", "moulded fibre", "molded fibre", "molded pulp", "moulded pulp"],
}

# -----------------------------------------------------------------------------
#  COMPANY WATCHLIST
#  Format: "Name shown in spreadsheet": ["ways", "it", "is", "written"]
#  Avoid short aliases that are also normal words (e.g. "Ball", "Crown").
# -----------------------------------------------------------------------------
COMPANIES = {
    "Smurfit Westrock": ["Smurfit Westrock", "Smurfit WestRock", "WestRock", "Smurfit Kappa"],
    "International Paper": ["International Paper"],
    "Graphic Packaging": ["Graphic Packaging"],
    "Packaging Corporation of America": ["Packaging Corporation of America", "Packaging Corp. of America", "Packaging Corp of America"],
    "Amcor": ["Amcor"],
    "Berry Global": ["Berry Global"],
    "Sonoco": ["Sonoco"],
    "Greif": ["Greif"],
    "Pactiv Evergreen": ["Pactiv Evergreen", "Pactiv"],
    "Novolex": ["Novolex"],
    "Sealed Air": ["Sealed Air", "SEE Cryovac", "Cryovac"],
    "Crown Holdings": ["Crown Holdings", "Crown Cork"],
    "Ball Corporation": ["Ball Corporation", "Ball Corp"],
    "Ardagh": ["Ardagh"],
    "Silgan": ["Silgan"],
    "Canpack": ["Canpack", "CANPACK"],
    "Trivium Packaging": ["Trivium Packaging", "Trivium"],
    "O-I Glass": ["O-I Glass", "Owens-Illinois"],
    "Verallia": ["Verallia"],
    "Vidrala": ["Vidrala"],
    "Gerresheimer": ["Gerresheimer"],
    "Stoelzle": ["Stoelzle", "Stölzle"],
    "Mondi": ["Mondi"],
    "DS Smith": ["DS Smith"],
    "Stora Enso": ["Stora Enso"],
    "Metsä Board": ["Metsä Board", "Metsa Board", "Metsä Group", "Metsa Group"],
    "UPM": ["UPM-Kymmene", "UPM Specialty", "UPM Raflatac"],
    "Billerud": ["Billerud", "BillerudKorsnäs"],
    "Holmen": ["Holmen"],
    "Sappi": ["Sappi"],
    "Klabin": ["Klabin"],
    "Suzano": ["Suzano"],
    "Georgia-Pacific": ["Georgia-Pacific", "Georgia Pacific"],
    "Pratt Industries": ["Pratt Industries"],
    "Green Bay Packaging": ["Green Bay Packaging"],
    "Clearwater Paper": ["Clearwater Paper"],
    "Cascades": ["Cascades Inc", "Cascades"],
    "Kruger": ["Kruger Packaging", "Kruger Inc"],
    "Domtar": ["Domtar"],
    "Sylvamo": ["Sylvamo"],
    "Huhtamaki": ["Huhtamaki", "Huhtamäki"],
    "Constantia Flexibles": ["Constantia Flexibles", "Constantia"],
    "ProAmpac": ["ProAmpac"],
    "TC Transcontinental": ["TC Transcontinental", "Transcontinental"],
    "Coveris": ["Coveris"],
    "Klöckner Pentaplast": ["Klöckner Pentaplast", "Klockner Pentaplast", "kp Films"],
    "Uflex": ["Uflex", "UFlex"],
    "Toppan": ["Toppan"],
    "Tetra Pak": ["Tetra Pak", "Tetra Laval"],
    "SIG Group": ["SIG Group", "SIG Combibloc"],
    "Elopak": ["Elopak"],
    "AptarGroup": ["AptarGroup", "Aptar"],
    "Berlin Packaging": ["Berlin Packaging"],
    "TricorBraun": ["TricorBraun"],
    "Graham Packaging": ["Graham Packaging"],
    "Plastipak": ["Plastipak"],
    "ALPLA": ["ALPLA", "Alpla"],
    "Mauser Packaging Solutions": ["Mauser Packaging", "Mauser"],
    "Schütz": ["Schütz", "SCHÜTZ", "Schutz Container"],
    "Ranpak": ["Ranpak"],
    "Pregis": ["Pregis"],
    "Veritiv": ["Veritiv"],
    "Mativ": ["Mativ"],
    "WinCup / Dart": ["Dart Container", "WinCup"],
    "Printpack": ["Printpack"],
    "Oji Holdings": ["Oji Holdings", "Oji Paper"],
    "Nine Dragons": ["Nine Dragons"],
}

# -----------------------------------------------------------------------------
#  CONTINENTS
#  A story mentioning places on one continent gets that continent; places on
#  two or more continents make it "Multi"; no places found = "Not specified".
#  Add place names, nationalities, states or cities as needed.
#  Australia and New Zealand are counted under Asia (Asia-Pacific).
# -----------------------------------------------------------------------------
CONTINENTS = {
    "North America": [
        "U.S.", "US", "USA", "United States", "America", "American", "Americas",
        "Canada", "Canadian", "Mexico", "Mexican", "Ontario", "Quebec", "British Columbia",
        "Alberta", "Manitoba", "Nova Scotia", "New Brunswick", "Saskatchewan", "Monterrey", "Guadalajara",
        "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut",
        "Delaware", "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa",
        "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan",
        "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire",
        "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio",
        "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota",
        "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington", "West Virginia",
        "Wisconsin", "Wyoming", "Carolinas", "Chicago", "Atlanta", "Houston", "Dallas",
        "Memphis", "Chattanooga", "Spokane", "Toronto", "Montreal", "Vancouver", "Niagara",
        "Puerto Rico", "Guatemala", "Costa Rica", "Panama", "Caribbean", "Central America",
    ],
    "South America": [
        "South America", "Latin America", "LatAm", "Brazil", "Brazilian", "Argentina",
        "Argentine", "Chile", "Chilean", "Colombia", "Colombian", "Peru", "Peruvian",
        "Ecuador", "Uruguay", "Paraguay", "Bolivia", "Venezuela", "São Paulo", "Sao Paulo",
    ],
    "Europe": [
        "Europe", "European", "EU", "E.U.", "UK", "U.K.", "Britain", "British", "England",
        "Scotland", "Scottish", "Wales", "Ireland", "Irish", "Germany", "German",
        "France", "French", "Italy", "Italian", "Spain", "Spanish", "Portugal", "Portuguese",
        "Netherlands", "Dutch", "Belgium", "Belgian", "Luxembourg", "Switzerland", "Swiss",
        "Austria", "Austrian", "Denmark", "Danish", "Norway", "Norwegian", "Sweden", "Swedish",
        "Finland", "Finnish", "Iceland", "Poland", "Polish", "Czech", "Slovakia", "Hungary",
        "Hungarian", "Romania", "Romanian", "Bulgaria", "Greece", "Greek", "Croatia", "Serbia",
        "Slovenia", "Estonia", "Latvia", "Lithuania", "Ukraine", "Ukrainian", "Türkiye",
        "Turkish", "Istanbul", "Russia", "Russian", "Nordic", "Scandinavia", "Scandinavian",
        "Baltic", "Balkans", "London", "Paris", "Berlin", "Madrid", "Milan", "Amsterdam",
        "Brussels", "Vienna", "Munich", "Hamburg", "Düsseldorf", "Barcelona", "Stockholm",
        "Helsinki", "PPWR",
    ],
    "Asia": [
        "Asia", "Asian", "Asia-Pacific", "APAC", "China", "Chinese", "Hong Kong", "Taiwan",
        "Japan", "Japanese", "Korea", "Korean", "India", "Indian", "Pakistan", "Bangladesh",
        "Sri Lanka", "Nepal", "Vietnam", "Vietnamese", "Thailand", "Thai", "Malaysia",
        "Malaysian", "Singapore", "Indonesia", "Indonesian", "Philippines", "Filipino",
        "Cambodia", "Cambodian", "Myanmar", "Laos", "Middle East", "Saudi Arabia", "Saudi",
        "UAE", "United Arab Emirates", "Dubai", "Abu Dhabi", "Qatar", "Kuwait", "Oman",
        "Bahrain", "Israel", "Israeli", "Jordan", "Iran", "Iraq", "Kazakhstan", "Uzbekistan",
        "Shanghai", "Beijing", "Shenzhen", "Guangdong", "Tokyo", "Osaka", "Seoul", "Mumbai",
        "Delhi", "Bangalore", "Chennai", "Tamil Nadu", "Gujarat", "Maharashtra", "Jakarta",
        "Bangkok", "Ho Chi Minh", "Hanoi", "Manila", "Kuala Lumpur",
        "Australia", "Australian", "New Zealand", "Sydney", "Melbourne",
    ],
    "Africa": [
        "Africa", "African", "South Africa", "Nigeria", "Nigerian", "Kenya", "Kenyan",
        "Egypt", "Egyptian", "Morocco", "Moroccan", "Ghana", "Ethiopia", "Tanzania", "Uganda",
        "Rwanda", "Algeria", "Tunisia", "Senegal", "Ivory Coast", "Côte d'Ivoire", "Cameroon",
        "Angola", "Mozambique", "Zambia", "Zimbabwe", "Namibia", "Botswana", "Mauritius",
        "Nairobi", "Lagos", "Johannesburg", "Cape Town", "Durban", "Casablanca", "Cairo",
    ],
}

# If a story names no place, the home continent of a watchlist company it
# mentions is used instead. Companies not listed here are ignored for this.
COMPANY_HOME_CONTINENT = {
    "North America": [
        "Smurfit Westrock", "International Paper", "Graphic Packaging",
        "Packaging Corporation of America", "Berry Global", "Sonoco", "Greif", "Pactiv Evergreen",
        "Novolex", "Sealed Air", "Crown Holdings", "Ball Corporation", "Silgan", "O-I Glass",
        "Georgia-Pacific", "Pratt Industries", "Green Bay Packaging", "Clearwater Paper",
        "Cascades", "Kruger", "Domtar", "Sylvamo", "ProAmpac", "TC Transcontinental",
        "AptarGroup", "Berlin Packaging", "TricorBraun", "Graham Packaging", "Plastipak",
        "Mauser Packaging Solutions", "Ranpak", "Pregis", "Veritiv", "Mativ", "WinCup / Dart",
        "Printpack",
    ],
    "South America": ["Klabin", "Suzano"],
    "Europe": [
        "Ardagh", "Canpack", "Trivium Packaging", "Verallia", "Vidrala", "Gerresheimer",
        "Stoelzle", "Mondi", "DS Smith", "Stora Enso", "Metsä Board", "UPM", "Billerud",
        "Holmen", "Huhtamaki", "Constantia Flexibles", "Coveris", "Klöckner Pentaplast",
        "Tetra Pak", "SIG Group", "Elopak", "ALPLA", "Schütz", "Amcor",
    ],
    "Asia": ["Uflex", "Toppan", "Oji Holdings", "Nine Dragons"],
    "Africa": ["Sappi"],
}
