from . import data, models, neural

TUTORIALS = data.TUTORIALS + models.TUTORIALS + neural.TUTORIALS
BY_SLUG = {t["slug"]: t for t in TUTORIALS}
