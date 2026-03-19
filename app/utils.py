def format_currency_short(num):
    if num >= 100000:
        return f"{num/100000:.1f}L".replace('.0L', 'L')
    elif num >= 1000:
        return f"{num/1000:.0f}K"
    return f"{int(num):,}"
