CATEGORY_KEYWORDS = {
    'uber': 'Travel',
    'ola': 'Travel',
    'bus': 'Travel',
    'train': 'Travel',
    'pizza': 'Food',
    'restaurant': 'Food',
    'canteen': 'Food',
    'grocery': 'Food',
    'movie': 'Entertainment',
    'netflix': 'Entertainment',
    'recharge': 'Bills',
    'electricity': 'Bills',
    'notebook': 'Stationery',
    'pen': 'Stationery',
    'book': 'Stationery',
}

def predict_category(description):
    description = description.lower()
    for keyword, category in CATEGORY_KEYWORDS.items():
        if keyword in description:
            return category
    return 'Other'