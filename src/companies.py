# Semiconductor companies by segment with CIK numbers

SEGMENTS = {
    "AI Compute (Fabless)": {
        "NVDA": 1045810,
        "AMD": 2488,
        "AVGO": 1730168,
        "MRVL": 1058057,
    },
    "AI Networking": {
        "ANET": 1594109,
        "CRDO": 1807794,
        "ALAB": 1824814,
        "SMTC": 802891,
        "MTSI": 1493594,
    },
    "AI Optics": {
        "LITE": 1633978,
        "COHR": 1857853,
        "FN": 1408710,
    },
    "Memory": {
        "MU": 723125,
        "WDC": 106040,
        "STX": 1137789,
    },
    "Semicap Equipment": {
        "LRCX": 707549,
        "KLAC": 319201,
        "AMAT": 6951,
        "ASML": 937966,
        "TER": 97210,
    },
    "Foundry": {
        "TSM": 1046179,
        "GFS": 1856431,
        "TSEM": 1101169,
        "AMKR": 1047127,
    },
    "Analog/Mixed Signal": {
        "TXN": 97476,
        "ADI": 6281,
        "ON": 1097864,
        "NXPI": 1413447,
        "MCHP": 827054,
        "MPWR": 1280452,
    },
    "Mobile/RF": {
        "QCOM": 804328,
        "SWKS": 4127,
        "QRVO": 1604778,
    },
}

def get_all_companies():
    """Return flat dict of all companies with their CIKs"""
    all_companies = {}
    for segment, companies in SEGMENTS.items():
        all_companies.update(companies)
    return all_companies

def get_company_segment(ticker):
    """Return the segment for a given ticker"""
    for segment, companies in SEGMENTS.items():
        if ticker in companies:
            return segment
    return None
