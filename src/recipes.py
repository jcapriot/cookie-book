"""Transcription of the handwritten cookie notebook (IMG_9982 - IMG_9991).

This file is the single source of truth. `build.py` turns it into:
  - recipes.md        (readable transcription)
  - cookie-book.html  (the scaling / shopping-list tool)

Ingredient fields
  q     quantity as written ("1 1/2", "4-5", "" if none given)
  u     unit: cup tbsp tsp pinch stick ml g oz lb each
  k     ingredient key (see DB below)
  eq    other measure she wrote next to it, e.g. "1 stick" or "191+ g"
  note  qualifier, e.g. "melted"
  grp   sub-heading: wet / dry / rolling / ...
"""

# ---------------------------------------------------------------------------
# Ingredient database: grams per US cup ("cup"), grams per single item ("each").
# Densities for flour/sugars/oats/etc. are backed out of the notebook's own
# gram numbers (e.g. 315 g = 2 1/4 cups flour -> 140 g/cup). All editable in the app.
# ---------------------------------------------------------------------------
CAT_DAIRY = "Dairy & eggs"
CAT_BAKE = "Flour, leavening & mixes"
CAT_SUGAR = "Sugars & syrups"
CAT_SPICE = "Spices & extracts"
CAT_MIX = "Chocolate, candy & mix-ins"
CAT_OTHER = "Cereal, oats & other"


def D(name, cat, cup=None, each=None, label=None, detail=None, pref=None):
    d = {"name": name, "cat": cat, "cup": cup, "each": each}
    if label:
        d["label"] = list(label)
    if detail:
        d["detail"] = detail
    if pref:
        d["pref"] = pref
    return d


DB = {
    # dairy & eggs
    "egg": D("eggs", CAT_DAIRY, each=50, label=("", "")),
    "yolk": D("egg yolks", CAT_DAIRY, each=18, label=("", "")),
    "butter": D("unsalted butter", CAT_DAIRY, cup=227, pref="stick"),
    "sbutter": D("salted butter", CAT_DAIRY, cup=227, pref="stick"),
    "cream_cheese": D("cream cheese", CAT_DAIRY, cup=227, pref="oz"),
    "ricotta": D("ricotta cheese", CAT_DAIRY, cup=246, pref="oz"),
    "milk": D("whole milk", CAT_DAIRY, cup=244),
    # flour, leavening, mixes
    "flour": D("all-purpose flour", CAT_BAKE, cup=140),
    "mix_devil": D("devil's food cake mix", CAT_BAKE, each=432, label=("box", "boxes"), detail="15.25 oz each"),
    "mix_red": D("red velvet cake mix", CAT_BAKE, each=432, label=("box", "boxes"), detail="15.25 oz each"),
    "mix_spice": D("spice cake mix", CAT_BAKE, each=432, label=("box", "boxes"), detail="15.25 oz each"),
    "mix_yellow": D("yellow cake mix", CAT_BAKE, each=432, label=("box", "boxes"), detail="15.25 oz each"),
    "pudding": D("vanilla pudding mix", CAT_BAKE, each=96, label=("box", "boxes"), detail="3.4 oz each"),
    "soda": D("baking soda", CAT_BAKE, cup=220),
    "bpowder": D("baking powder", CAT_BAKE, cup=192),
    "cornstarch": D("cornstarch", CAT_BAKE, cup=128),
    "cocoa": D("cocoa powder", CAT_BAKE, cup=85),
    "meringue": D("meringue powder", CAT_BAKE, cup=150),
    "salt": D("salt", CAT_BAKE, cup=288),
    "csalt": D("coarse salt", CAT_BAKE, cup=200),
    # sugars & syrups
    "sugar": D("granulated sugar", CAT_SUGAR, cup=200),
    "brown": D("brown sugar", CAT_SUGAR, cup=213),
    "dbrown": D("dark brown sugar", CAT_SUGAR, cup=213),
    "lbrown": D("light brown sugar", CAT_SUGAR, cup=213),
    "psugar": D("powdered (confectioners') sugar", CAT_SUGAR, cup=120),
    "molasses": D("molasses", CAT_SUGAR, cup=340),
    "karo": D("light corn syrup (Karo)", CAT_SUGAR, cup=312, each=624, label=("bottle", "bottles"), detail="16 fl oz each"),
    # spices & extracts
    "vanilla": D("vanilla extract", CAT_SPICE, cup=208),
    "almond": D("almond extract", CAT_SPICE, cup=208),
    "peppermint": D("peppermint extract", CAT_SPICE, cup=208),
    "cinnamon": D("cinnamon", CAT_SPICE, cup=125),
    "ginger": D("ground ginger", CAT_SPICE, cup=88),
    "nutmeg": D("nutmeg", CAT_SPICE, cup=110),
    "cloves": D("ground cloves", CAT_SPICE, cup=104),
    "allspice": D("allspice", CAT_SPICE, cup=105),
    "cardamom": D("cardamom", CAT_SPICE, cup=100),
    "lemonjuice": D("lemon juice", CAT_SPICE, cup=245),
    "water": D("water", CAT_SPICE, cup=237),
    # chocolate, candy, mix-ins
    "chips": D("semi-sweet chocolate chips", CAT_MIX, cup=170),
    "bchips": D("butterscotch chips", CAT_MIX, cup=170, pref="oz"),
    "mms": D("M&M's", CAT_MIX, cup=190),
    "sprinkles": D("sprinkles", CAT_MIX, cup=170),
    "candycane": D("candy canes", CAT_MIX, cup=130),
    "raisins": D("raisins", CAT_MIX, cup=165),
    "jam": D("strawberry preserves", CAT_MIX, cup=320),
    "marsh": D("marshmallows", CAT_MIX, pref="oz"),
    # cereal, oats, other
    "oats": D("old-fashioned rolled oats", CAT_OTHER, cup=90),
    "krispies": D("Rice Krispies cereal", CAT_OTHER, cup=28),
    "pb": D("creamy peanut butter", CAT_OTHER, cup=259),
    "shorten": D("shortening", CAT_OTHER, cup=185),
    "pumpkin": D("canned pumpkin", CAT_OTHER, cup=245, each=454, label=("can", "cans"), detail="1 lb each"),
}

CATEGORY_ORDER = [
    "Cake Mix Cookies",
    "Cookies",
    "Frostings & Icings",
    "Bars & Treats",
    "Bread",
]


def I(q, u, k, eq="", note="", grp=""):
    return {"q": q, "u": u, "k": k, "eq": eq, "note": note, "grp": grp}


def R(id, title, cat, margin, src, ings, steps=(), pairs=(), notes=""):
    return {
        "id": id, "title": title, "cat": cat, "margin": margin, "src": src,
        "pairs": list(pairs), "notes": notes, "ings": ings, "steps": list(steps),
    }


RECIPES = [
    # ------------------------------------------------------------------ IMG_9982
    R("devils-mint", "Devil's Food & Mint (candy cane)", "Cake Mix Cookies", 3, "IMG_9982", [
        I("2", "each", "egg", grp="wet"),
        I("1/2", "cup", "butter", eq="1 stick", grp="wet"),
        I("1", "tsp", "peppermint", grp="wet"),
        I("1", "each", "mix_devil", eq="15.25 oz", grp="dry"),
        I("2", "tbsp", "cocoa", grp="dry"),
        I("1", "cup", "candycane", note="crushed", grp="dry"),
    ], [
        "Mix wet, cream",
        "Separate bowl, mix dry",
        "Combine dry into wet",
        "Bake 375°F 10 min (until done)",
    ], notes="⚠️ The amount of crushed candy cane is partly inked out; it reads \"1 cup\"."),

    R("red-velvet", "Red Velvet + Cream Cheese Frosting", "Cake Mix Cookies", 3, "IMG_9982", [
        I("2", "each", "egg", grp="wet"),
        I("1/2", "cup", "butter", grp="wet"),
        I("1", "each", "mix_red", eq="15.25 oz", grp="dry"),
        I("2", "tbsp", "cocoa", grp="dry"),
    ], [], pairs=["cream-cheese-frosting"],
        notes="⚠️ There is an empty bullet under the wet ingredients and no steps written. "
              "Probably the same method as Devil's Food & Mint."),

    R("cream-cheese-frosting", "Cream Cheese Frosting", "Frostings & Icings", 2, "IMG_9982", [
        I("8", "oz", "cream_cheese"),
        I("1/2", "cup", "butter", eq="1 stick"),
        I("1/2", "tsp", "vanilla"),
        I("1", "pinch", "salt"),
        I("300-330", "g", "psugar"),
        I("", "each", "sprinkles", note="green & red?"),
    ]),

    # ------------------------------------------------------------------ IMG_9983
    R("spice-cake", "Spice Cake Cookies + Buttercream Frosting", "Cake Mix Cookies", 3, "IMG_9983", [
        I("2", "each", "egg", grp="wet"),
        I("1/2", "cup", "butter", eq="1 stick", grp="wet"),
        I("1", "each", "mix_spice", grp="dry"),
        I("2", "tbsp", "flour", grp="dry"),
    ], [], pairs=["buttercream"],
        notes="⚠️ No steps written; probably the same method as Devil's Food & Mint."),

    R("buttercream", "Buttercream Frosting", "Frostings & Icings", 2, "IMG_9983", [
        I("1", "cup", "butter", eq="2 sticks", note="room temp"),
        I("4-5", "cup", "psugar", eq="480-600 g"),
        I("1/4", "cup", "milk", eq="60 ml", note="room temp"),
        I("2", "tsp", "vanilla"),
        I("1", "pinch", "salt"),
        I("", "each", "sprinkles", note="?"),
    ], notes="⚠️ Gram range reads \"480-600 g\" (the 6 is written like \"l6\")."),

    R("yellow-cake", "Yellow Cake Mix + M&M's / Sprinkles", "Cake Mix Cookies", 4, "IMG_9983", [
        I("2", "each", "egg", grp="wet"),
        I("1/2", "cup", "butter", grp="wet"),
        I("1", "each", "mix_yellow", grp="dry"),
        I("2", "tbsp", "flour", grp="dry"),
        I("1", "cup", "mms", note="or sprinkles", grp="dry"),
    ], [], notes="⚠️ Margin: a small \"2\" sits above \"M&M's\" and another above \"sprinkles\" "
                 "(maybe 2 batches of each?). No steps written."),

    # ------------------------------------------------------------------ IMG_9984
    R("choc-chip", "Chocolate Chip Cookies", "Cookies", 3, "IMG_9984", [
        I("2", "stick", "butter", eq="1/2 lb", grp="wet"),
        I("3/4", "cup", "dbrown", eq="160 g", note="notebook said 191+ g", grp="wet"),
        I("10", "tbsp", "sugar", eq="3/4 cup - 2 tbsp (130 g)", grp="wet"),
        I("2", "each", "egg", grp="wet"),
        I("1", "tsp", "vanilla", note="maybe + 1/4 tsp?", grp="wet"),
        I("2 1/4", "cup", "flour", eq="315 g", grp="dry"),
        I("1", "tsp", "soda", grp="dry"),
        I("1", "tsp", "salt", grp="dry"),
        I("2", "cup", "chips", eq="12 oz", grp="dry"),
    ], [
        "Center rack in oven, preheat 350-375°F",
        "Cream butter & sugar",
        "Beat in eggs & vanilla",
        "Combine dry ingredients (separate bowl)",
        "Add dry ingredients to wet, mix",
        "Fold / mix in chocolate chips",
        "Scoop onto tray. Bake 8-10 min",
    ]),

    R("gingerbread", "Gingerbread Crinkle Cookies", "Cookies", 4, "IMG_9984, IMG_9985", [
        I("1/4", "cup", "butter", eq="1/2 stick", note="melted", grp="wet"),
        I("2/3", "cup", "dbrown", eq="142 g", note="notebook said 170 g", grp="wet"),
        I("1", "tbsp", "molasses", note="\"OG\" (original) molasses", grp="wet"),
        I("2", "each", "egg", grp="wet"),
        I("1", "tsp", "vanilla", grp="wet"),
        I("1 2/3", "cup", "flour", eq="233 g", grp="dry"),
        I("3/4", "tsp", "bpowder", grp="dry"),
        I("1/4", "tsp", "salt", eq="1/8 tsp?", grp="dry"),
        I("1 1/4", "tsp", "cinnamon", grp="dry"),
        I("1 1/4", "tsp", "ginger", grp="dry"),
        I("1/4", "tsp", "nutmeg", grp="dry"),
        I("1/4", "tsp", "cloves", grp="dry"),
        I("1/4", "tsp", "allspice", grp="dry"),
        I("1/8", "tsp", "cardamom", grp="dry"),
        I("1/2", "cup", "psugar", note="or a bit more", grp="rolling"),
    ], [
        "Combine all dry ingredients",
        "Separate bowl (mixer): combine wet ingredients",
        "Add dry to wet & mix",
        "Chill dough 2 hrs",
        "Oven at 350°F, center rack, parchment paper",
        "Scoop & roll dough into balls, coat in powdered sugar",
        "Bake ~10 min",
    ], notes="⚠️ Brown sugar was written \"2/3 cup (170 g)\" - 170 g is closer to 3/4 cup, so the cup amount may be off "
             "(grams here now use 213 g/cup). Salt reads \"1/4 (1/8 tsp)\". Cardamom amount is partly inked out (1/8 tsp?)."),

    # ------------------------------------------------------------------ IMG_9985
    R("gooey-butter", "Gooey Butter Cookies", "Cookies", 4, "IMG_9985", [
        I("1", "stick", "butter", eq="1/2 cup", grp="wet"),
        I("291", "g", "sugar", grp="wet"),
        I("8", "oz", "cream_cheese", grp="wet"),
        I("2", "each", "egg", grp="wet"),
        I("4.5", "tsp", "vanilla", eq="1 1/2 tbsp", grp="wet"),
        I("1.5", "tsp", "bpowder", grp="dry"),
        I("1", "tsp", "salt", grp="dry"),
        I("407", "g", "flour", grp="dry"),
        I("1/2", "cup", "psugar", note="or a bit more", grp="rolling"),
    ], [
        "Combine all dry ingredients",
        "Mixer: combine butter & sugar (cream)",
        "Combine remaining wet ingredients",
        "Mix dry into wet",
        "Chill dough (preheat oven 350°F)",
        "Scoop / roll balls, cover in powdered sugar",
        "Bake 11-15 min",
    ]),

    # ------------------------------------------------------------------ IMG_9986
    R("oatmeal-raisin", "Oatmeal Raisin Cookies + Royal Icing Drizzle", "Cookies", 2, "IMG_9986", [
        I("2", "stick", "butter", grp="wet"),
        I("3/4", "cup", "sugar", eq="150 g", grp="wet"),
        I("1/2", "cup", "dbrown", eq="107 g", note="notebook said 164 g?", grp="wet"),
        I("2", "each", "egg", grp="wet"),
        I("1 1/2", "tsp", "vanilla", grp="wet"),
        I("216", "g", "flour", note="or a little more (\"216+\")", grp="dry"),
        I("1/4", "tsp", "soda", note="+ a smidge", grp="dry"),
        I("1", "tsp", "salt", note="or a little more (\"1 tsp+\")", grp="dry"),
        I("1/2", "tsp", "cinnamon", grp="dry"),
        I("3", "cup", "oats", eq="270 g", grp="dry"),
        I("1", "cup", "raisins", eq="6 oz", grp="dry"),
    ], [
        "Center oven rack, preheat 350°F",
        "Combine dry (powdered) ingredients",
        "In mixer, cream butter & sugar",
        "Combine rest of wet ingredients with the butter & sugar",
        "Mix in powdered (dry) ingredients",
        "Slowly mix in oats, then raisins",
        "Scoop onto sheet. Bake 10-15 min",
        "Drizzle with icing when cool",
    ], pairs=["royal-icing"],
        notes="Dark brown sugar grams were written \"164 g\"; corrected to 213 g/cup (107 g for 1/2 cup)."),

    R("royal-icing", "Royal Icing", "Frostings & Icings", 3, "IMG_9986", [
        I("480", "g", "psugar", eq="4 cups"),
        I("3", "tbsp", "meringue"),
        I("9-10", "tbsp", "water", note="+ more?"),
    ], notes="Her note: work with sugar cookies to not waste icing. No method written."),

    # ------------------------------------------------------------------ IMG_9987
    R("pb-rice-krispies", "Peanut Butter Chocolate Rice Krispies", "Bars & Treats", None, "IMG_9987", [
        I("2", "cup", "sugar", eq="400 g"),
        I("1", "each", "karo", note="light"),
        I("16-18", "oz", "pb", note="creamy"),
        I("12", "cup", "krispies", eq="324 g"),
        I("12", "oz", "chips", note="semi-sweet"),
        I("11", "oz", "bchips", eq="1 bag"),
    ], [
        "Mix sugar & syrup in pot over medium heat - bring to a bubble, not a boil, & combine",
        "Remove from heat, stir in PB",
        "Combine liquid & Rice Krispies (mix)",
        "Pour into 2 ~13x9 pans and press into place",
        "Melt chips together (small microwave increments)",
        "Cover PB Rice Krispies with choco-butterscotch mix, spread & smooth",
    ]),

    R("pbj", "Peanut Butter & Jelly Cookies", "Cookies", 2, "IMG_9987, IMG_9988", [
        I("1/2", "cup", "butter", eq="1 stick", note="melted", grp="wet"),
        I("3/4", "cup", "pb", eq="194 g", note="creamy", grp="wet"),
        I("1/2", "cup", "lbrown", eq="107 g", grp="wet"),
        I("1/4", "cup", "sugar", eq="50 g", grp="wet"),
        I("1", "each", "egg", grp="wet"),
        I("1", "each", "yolk", grp="wet"),
        I("1", "tsp", "vanilla", grp="wet"),
        I("1 3/4", "cup", "flour", eq="245 g", grp="dry"),
        I("1", "tbsp", "cornstarch", grp="dry"),
        I("1/2", "tsp", "soda", grp="dry"),
        I("1/2", "tsp", "csalt", eq="1/4 tsp salt", grp="dry"),
        I("1/4", "tsp", "cinnamon", note="ground", grp="dry"),
        I("1/2", "cup", "jam", grp="dry"),
    ], [
        "Combine melted butter, PB, sugars (in mixer)",
        "Add egg & yolk, vanilla, stir until smooth",
        "Separate bowl: combine dry ingredients",
        "Add & stir dry into wet ingredients",
        "Dollop jam over cookie dough and cut/combine jam into the dough - swirl thru, don't mix fully",
        "Chill dough 1 hr",
        "Preheat oven 375°F, center rack, parchment paper",
        "Scoop, roll, slightly flatten dough",
        "Bake 9-10 (small) or 12-13 (large) (spread, center mostly set)",
    ]),

    # ------------------------------------------------------------------ IMG_9988
    R("pizzelles", "Pizzelles", "Cookies", 3, "IMG_9988", [
        I("1/2", "cup", "butter", eq="1 stick", grp="wet"),
        I("150", "g", "sugar", grp="wet"),
        I("3", "each", "egg", grp="wet"),
        I("1", "tsp", "almond", grp="wet"),
        I("2", "tsp", "bpowder", grp="dry"),
        I("245", "g", "flour", grp="dry"),
        I("3/8", "tsp", "salt", grp="dry"),
        I("", "each", "psugar", note="for dusting", grp="dry"),
    ], [
        "Combine dry",
        "Mix wet",
        "Combine dry and wet",
        "Chill dough",
        "Scoop onto iron",
        "Dust with powdered sugar",
    ]),

    R("pumpkin-bread", "Pumpkin Bread", "Bread", 3, "IMG_9988, IMG_9989", [
        I("2/3", "cup", "shorten", eq="123 g", grp="wet"),
        I("2 2/3", "cup", "sugar", eq="533 g + a small amount", grp="wet"),
        I("4", "each", "egg", grp="wet"),
        I("1", "each", "pumpkin", eq="1 lb", grp="wet"),
        I("2/3", "cup", "water", grp="wet"),
        I("3 1/3", "cup", "flour", eq="467 g", grp="dry"),
        I("2", "tsp", "soda", grp="dry"),
        I("1 1/2", "tsp", "salt", grp="dry"),
        I("1/2", "tsp", "bpowder", grp="dry"),
        I("2", "tsp", "cinnamon", grp="dry"),
        I("2", "tsp", "cloves", grp="dry"),
    ], [
        "Preheat 350°F, grease 2 9x5x3\" loaf pans",
        "Cream shortening & sugar in mixer",
        "Combine remaining wet ingredients",
        "Separate bowl: combine dry ingredients",
        "Mix dry ingredients into wet",
        "Pour into pans, bake 70 min or until a test stick comes out clean",
    ], notes="⚠️ Margin note: \"not adjusted for altitude ???\" and the batch number reads \"3?\". "
             "The 2 tsp cloves is underlined/bold, so it looks intentional."),

    # ------------------------------------------------------------------ IMG_9989
    R("rice-krispie-treats", "Rice Krispie Treats + Sprinkles", "Bars & Treats", 4, "IMG_9989", [
        I("6", "tbsp", "sbutter", eq="85 g"),
        I("15", "oz", "marsh", eq="425 g"),
        I("1", "tsp", "vanilla"),
        I("6", "cup", "krispies", eq="175 g"),
        I("3", "tbsp", "sprinkles"),
    ], [
        "Lightly grease 13x9 pan with butter / line with parchment paper",
        "Melt butter in saucepan (med-low)",
        "Add marshmallows, stir until melted (below medium)",
        "Stir in vanilla extract",
        "Remove from heat and stir in cereal & sprinkles",
        "Press into pan & shape, etc.",
    ]),

    # ------------------------------------------------------------------ IMG_9990
    R("ricotta", "Ricotta Cheese Cookies", "Cookies", 2, "IMG_9990", [
        I("1", "stick", "butter", grp="wet"),
        I("194", "g", "sugar", eq="1 cup", grp="wet"),
        I("8.75", "oz", "ricotta", grp="wet"),
        I("1", "each", "egg", grp="wet"),
        I("3", "tsp", "vanilla", eq="1 tbsp", grp="wet"),
        I("1", "tsp", "bpowder", grp="dry"),
        I("289", "g", "flour", grp="dry"),
        I("1/2", "tsp", "salt", grp="dry"),
    ], [
        "In mixer, cream butter & sugar",
        "Combine remaining wet ingredients",
        "In separate bowl, combine dry ingredients",
        "Chill (recommended)",
        "Scoop onto sheet. Bake 360°F 12 min",
    ], pairs=["lemon-glaze"]),

    R("lemon-glaze", "Lemon Glaze / Icing", "Frostings & Icings", None, "IMG_9990", [
        I("1", "tbsp", "butter", note="melted"),
        I("3 1/2", "cup", "psugar", eq="420 g"),
        I("2", "tbsp", "lemonjuice"),
        I("1", "tsp", "vanilla"),
        I("4-6", "tbsp", "milk"),
    ], [
        "Whisk together sugar, butter, lemon, extract, 4 tbsp milk",
        "Depending on thickness, add 1 tsp milk at a time",
        "Add sprinkles after icing",
    ]),

    # ------------------------------------------------------------------ IMG_9991
    R("snickerdoodle", "Snickerdoodle Cookies (+ pudding)", "Cookies", 2, "IMG_9991", [
        I("2", "cup", "butter", eq="4 sticks", grp="wet"),
        I("352", "g", "brown", grp="wet"),
        I("2", "each", "pudding", eq="3.4 oz each", grp="wet"),
        I("5", "each", "egg", grp="wet"),
        I("4", "tsp", "vanilla", grp="wet"),
        I("748", "g", "flour", grp="dry"),
        I("1.5", "tsp", "soda", grp="dry"),
        I("1", "tsp", "salt", grp="dry"),
        I("2", "tsp", "cinnamon", grp="dry"),
        I("4", "tbsp", "sugar", grp="rolling"),
        I("4", "tsp", "cinnamon", grp="rolling"),
    ], [
        "Cream together butter & brown sugar",
        "Combine remaining wet ingredients",
        "In separate bowl, combine dry ingredients",
        "Add dry to wet slowly",
        "Chill for ease of rolling",
        "Scoop, roll balls in cinnamon sugar",
        "Bake 350°F for 8 min+",
    ]),

    R("sugar-cookies", "Sugar Cookies + Royal Icing (see Oatmeal Raisin)", "Cookies", 3, "IMG_9991", [
        I("12", "tbsp", "butter", eq="1.5 sticks", grp="wet"),
        I("200", "g", "sugar", grp="wet"),
        I("2", "each", "egg", grp="wet"),
        I("2", "tsp", "almond", note="or vanilla / lemon extract", grp="wet"),
        I("358", "g", "flour", grp="dry"),
        I("3/4", "tsp", "bpowder", grp="dry"),
        I("1", "tsp", "salt", grp="dry"),
    ], [
        "Cream butter and sugar",
        "Combine all wet ingredients",
        "In separate bowl, combine dry ingredients",
        "Combine wet & dry",
        "Chill, roll & cut out",
        "Bake 350°F 8-12 min",
    ], pairs=["royal-icing"],
        notes="⚠️ The tbsp amount (12) is written over another number; 12 tbsp = 1.5 sticks matches. "
              "Butter isn't marked unsalted here."),
]
