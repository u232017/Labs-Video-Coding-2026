COLOR_EFFECTS = ("original", "sepia", "black-and-white", "negative")


def color_effect_filter(effect):
    filters = {
        "original": None,
        "sepia": "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131",
        "black-and-white": "hue=s=0",
        "negative": "negate",
    }
    try:
        return filters[effect]
    except KeyError as error:
        raise ValueError(f"Unsupported color effect: {effect}") from error
