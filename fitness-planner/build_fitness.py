"""Fit Planner 2027: three printable, fillable A4 editions.

  Vegetarian  -> green cover
  Vegan       -> orange cover
  Meat lovers -> red cover

Each edition has: cover, how-to, profile, progress tracker, season meal ideas,
recipe cards, monthly reviews, 52 weekly gym pages and 52 weekly meal-prep pages,
and notes. Tick (done) and cross (missed) boxes are fillable form fields.

Macros are approximate per serving. Check them with a tracking app or a
registered dietitian before relying on them.

Run: python3 build_fitness.py
"""
import datetime as dt
import itertools
import os

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

BRAND = "Willness"
LOGO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "willness-logo.png")

FD = "/usr/share/fonts/truetype/crosextra/"
for _name, _file in [
    ("Serif", "Caladea-Regular"),
    ("Serif-Bold", "Caladea-Bold"),
    ("Serif-Italic", "Caladea-Italic"),
    ("Body", "Carlito-Regular"),
    ("Body-Bold", "Carlito-Bold"),
    ("Body-Italic", "Carlito-Italic"),
]:
    pdfmetrics.registerFont(TTFont(_name, FD + _file + ".ttf"))

W, H = A4
pdfmetrics.registerFont(TTFont("Display", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
HERE = os.path.dirname(os.path.abspath(__file__))
INK = HexColor("#2B2B2B")
SOFT = HexColor("#6E6E6E")
GRID = HexColor("#CFCFCF")
_uid = itertools.count(1)


def uid(prefix):
    return f"{prefix}_{next(_uid)}"


EDITIONS = {
    "vegetarian": {"file": "Willness-Fit-Planner-2027-Vegetarian-GREEN.pdf", "title": "Vegetarian Edition",
                   "main": "#2E8B57", "tint": "#E0F2E8", "icon": "leaf"},
    "vegan": {"file": "Willness-Fit-Planner-2027-Vegan-ORANGE.pdf", "title": "Vegan Edition",
              "main": "#E8771E", "tint": "#FCEBDC", "icon": "carrot"},
    "meat": {"file": "Willness-Fit-Planner-2027-Meat-Lovers-RED.pdf", "title": "Meat Lovers Edition",
             "main": "#B71C1C", "tint": "#F8DEDE", "icon": "steak"},
}

SEASONS = {
    "Winter": ("#3D6E8F", "#DCEAF3", (12, 1, 2)),
    "Spring": ("#6E9E2F", "#EAF4D6", (3, 4, 5)),
    "Summer": ("#D98C00", "#FBEFCB", (6, 7, 8)),
    "Autumn": ("#A8512A", "#F4DFD3", (9, 10, 11)),
}

MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]

MONTH_QUOTES = [
    "Strong is built one ordinary session at a time.",
    "Fuel the work you want to see.",
    "Progress is measured in showing up, not in perfect days.",
    "Your body keeps the promises you make to it.",
    "Sweat now, shine later.",
    "Rest is part of the training plan.",
    "Every rep counts, even the slow ones.",
    "Eat for the energy you need, train for the strength you want.",
    "Consistency beats intensity, every single time.",
    "Small wins stack into big changes.",
    "Be proud of the effort, not only the result.",
    "Finish the year stronger than you started it.",
]

WEEK_QUOTES = [
    "Show up for the first five minutes. The rest often follows.",
    "Your only competition is who you were last week.",
    "Train the habit, and the body will follow.",
    "A plan on paper beats a good intention every time.",
    "Lift heavy things, put down heavy thoughts.",
    "Food is fuel, so choose what helps you rise.",
    "Recovery is where the strength is built.",
    "Stronger legs, stronger days.",
    "Prep today so tomorrow is easy.",
    "Movement is medicine. Take a dose today.",
    "Be patient. Muscle takes time, and so does trust in yourself.",
    "Make the boring things your favourite habits.",
    "Hydrate like it is part of the workout, because it is.",
    "Every meal is a chance to nourish your goals.",
    "The gym is a place where you meet your future self.",
    "Good sleep is the cheapest performance booster there is.",
    "Start where you are. Use what you have. Do what you can.",
    "Consistency is quieter than motivation, and far more reliable.",
    "Celebrate the sessions you finished, not the ones you missed.",
    "Eat the rainbow, lift the weights, and enjoy the process.",
]


def R(name, kcal, p, c, f, ing, method):
    return {"name": name, "kcal": kcal, "p": p, "c": c, "f": f, "ing": ing, "method": method}


RECIPES = {
    "meat": {
        "Winter": [
            R("Beef & Sweet Potato Chilli", 560, 42, 58, 16,
              ["150 g lean beef mince", "150 g sweet potato, cubed", "80 g kidney beans, drained",
               "200 g chopped tomatoes", "Chilli, cumin, smoked paprika, garlic"],
              "Brown the mince with garlic and spices. Add the potato, tomatoes and beans. Simmer 25 min until the potato is soft. Serve with 60 g dry brown rice."),
            R("Chicken & Lentil Soup", 480, 40, 52, 11,
              ["150 g chicken breast", "60 g red lentils", "1 carrot, 1 celery stick, 1 onion",
               "750 ml stock", "Thyme, bay, black pepper"],
              "Simmer the lentils and vegetables in the stock for 15 min. Add the chicken and poach 12 min. Shred the chicken back in and season."),
            R("Salmon, Roast Roots & Quinoa", 590, 40, 50, 20,
              ["140 g salmon fillet", "150 g parsnip and carrot", "75 g dry quinoa",
               "1 tsp olive oil", "Lemon, dill"],
              "Roast the vegetables at 200 °C for 25 min. Bake the salmon for 12 min. Cook the quinoa and serve everything with lemon and dill."),
            R("Turkey & Black Bean Bowl", 540, 44, 60, 12,
              ["150 g turkey mince", "80 g black beans", "60 g dry brown rice",
               "Sweetcorn, red pepper, lime", "Cumin, chilli flakes"],
              "Brown the turkey with the spices. Warm the beans and sweetcorn. Serve on the cooked rice with pepper and a squeeze of lime."),
        ],
        "Spring": [
            R("Lemon Herb Chicken & New Potatoes", 520, 46, 48, 14,
              ["160 g chicken breast", "150 g new potatoes", "100 g green beans",
               "Lemon zest, rosemary, garlic", "1 tsp olive oil"],
              "Roast the potatoes at 200 °C for 25 min. Add the seasoned chicken and bake 18 min. Steam the beans for 4 min and serve with lemon."),
            R("Turkey & Pea Risotto", 510, 38, 62, 12,
              ["130 g turkey breast, diced", "70 g arborio rice (dry)", "100 g frozen peas",
               "500 ml hot stock", "Parmesan, lemon, mint"],
              "Toast the rice, then add stock a ladle at a time for 18 min. Add the turkey for the last 8 min, then the peas. Finish with parmesan, lemon and mint."),
            R("Cod with Spring Greens & Potatoes", 480, 40, 50, 10,
              ["150 g cod loin", "150 g baby potatoes", "120 g spring greens or spinach",
               "Garlic, lemon, parsley", "1 tsp rapeseed oil"],
              "Boil the potatoes for 15 min. Bake the cod with lemon and garlic for 12 min. Wilt the greens in a hot pan and serve together."),
            R("Beef & Broccoli Rice Stir-fry", 560, 42, 60, 16,
              ["150 g lean beef strips", "120 g broccoli florets", "70 g dry jasmine rice",
               "1 tbsp reduced-salt soy sauce", "Ginger, garlic, spring onion"],
              "Sear the beef quickly in a hot pan and set aside. Stir-fry the broccoli 4 min, return the beef and add the sauce. Serve over the rice."),
        ],
        "Summer": [
            R("Chicken Fajita Bowl", 540, 46, 56, 13,
              ["160 g chicken breast", "60 g dry brown rice", "1 pepper and 1 onion, sliced",
               "60 g black beans", "Lime, coriander, fajita spice"],
              "Slice the chicken and toss in spice. Cook in a hot pan with the pepper and onion for 10 min. Serve on rice with beans, lime and coriander."),
            R("Tuna & White Bean Salad", 470, 42, 46, 11,
              ["1 can tuna in spring water (120 g drained)", "120 g cannellini beans",
               "Cucumber, cherry tomatoes, red onion", "Lemon, olive oil, oregano", "60 g wholemeal bread"],
              "Mix the beans, vegetables and tuna. Dress with lemon, a little oil and oregano. Serve with the bread."),
            R("Steak & Corn Quinoa Salad", 580, 44, 52, 20,
              ["130 g lean sirloin steak", "75 g dry quinoa", "100 g sweetcorn",
               "Rocket, cherry tomatoes", "Lime, chilli, coriander"],
              "Season and sear the steak 3 min each side, then rest. Cook the quinoa. Toss with corn, tomatoes and rocket. Slice the steak on top."),
            R("Turkey Lettuce-Wrap Quinoa Bowl", 480, 40, 48, 12,
              ["150 g turkey mince", "60 g dry quinoa", "Gem lettuce cups",
               "Carrot, cucumber, sesame seeds", "Ginger, soy, rice vinegar"],
              "Cook the turkey with ginger and a splash of soy. Serve in lettuce cups over quinoa, topped with carrot, cucumber and sesame."),
        ],
        "Autumn": [
            R("Beef & Barley Stew", 540, 40, 60, 14,
              ["150 g lean beef stewing steak", "60 g dry pearl barley", "1 carrot, 1 leek, 1 celery",
               "500 ml beef stock", "Thyme, bay, black pepper"],
              "Brown the beef, then simmer it with stock, barley and vegetables for 60 min until tender. Season and serve hot."),
            R("Roast Chicken, Squash & Kale", 510, 46, 44, 15,
              ["160 g chicken thigh (skinless)", "150 g butternut squash", "80 g kale",
               "60 g dry wild rice", "Sage, garlic, lemon"],
              "Roast the chicken and squash with sage and garlic at 200 °C for 30 min. Cook the rice. Wilt the kale and serve with lemon."),
            R("Salmon with Pumpkin Quinoa", 560, 40, 52, 18,
              ["140 g salmon fillet", "75 g dry quinoa", "150 g pumpkin, cubed",
               "Spinach, lemon, chilli flakes", "1 tsp olive oil"],
              "Roast the pumpkin 25 min. Bake the salmon 12 min. Cook the quinoa and fold in the pumpkin and spinach. Top with salmon and lemon."),
            R("Pork Tenderloin, Apple & Sweet Potato Mash", 500, 44, 50, 12,
              ["140 g pork tenderloin", "150 g sweet potato", "1 apple, sliced",
               "Mustard, thyme, sage", "1 tsp rapeseed oil"],
              "Sear the pork, then roast with apple at 200 °C for 18 min and rest. Boil and mash the sweet potato. Serve together with mustard and thyme."),
        ],
    },
    "vegetarian": {
        "Winter": [
            R("Egg & Spinach Breakfast Bake", 500, 34, 36, 22,
              ["3 eggs + 1 egg white", "120 g spinach", "100 g cottage cheese",
               "1 slice wholemeal toast", "Garlic, onion, paprika"],
              "Soften onion and spinach. Whisk eggs with cottage cheese and spices, pour over, then bake at 180 °C for 15 min. Serve with toast."),
            R("Chickpea & Squash Curry with Rice", 520, 24, 78, 12,
              ["150 g chickpeas, cooked", "150 g butternut squash", "100 g Greek yogurt (side)",
               "60 g dry basmati rice", "Curry powder, ginger, tomatoes"],
              "Fry spices with ginger. Add squash and tomatoes and simmer 20 min. Stir in the chickpeas. Serve with rice and a spoon of yogurt."),
            R("Lentil-Stuffed Peppers with Feta", 480, 28, 56, 16,
              ["80 g dry green lentils", "2 peppers", "40 g feta",
               "Onion, garlic, oregano", "Tomato passata 150 g"],
              "Cook lentils and mix with sautéed onion, garlic and passata. Stuff the halved peppers, top with feta and bake at 190 °C for 25 min."),
            R("Paneer & Winter Greens with Bulgur", 540, 36, 52, 20,
              ["120 g paneer", "60 g dry bulgur wheat", "120 g kale or cavolo nero",
               "Cumin, lemon, garlic", "1 tsp rapeseed oil"],
              "Cook bulgur. Pan-fry paneer until golden. Wilt greens with garlic and cumin. Serve together with lemon."),
        ],
        "Spring": [
            R("Asparagus & Feta Frittata", 500, 34, 30, 26,
              ["3 eggs + 2 egg whites", "100 g asparagus", "40 g feta",
               "100 g new potatoes, cooked", "Dill, black pepper"],
              "Fry potatoes and asparagus in an oven-proof pan. Pour over whisked eggs, add feta and cook on the hob 3 min, then bake at 180 °C for 10 min."),
            R("Pea & Mint Orzo with Halloumi", 560, 32, 62, 20,
              ["60 g dry orzo", "100 g frozen peas", "100 g halloumi",
               "Lemon, mint, olive oil", "Spinach, 50 g"],
              "Cook the orzo and add peas for the last 3 min. Grill sliced halloumi. Toss with spinach, lemon, mint and oil."),
            R("Greek Yogurt Berry Oat Bowl", 470, 36, 56, 12,
              ["200 g Greek yogurt (0%)", "50 g rolled oats", "120 g mixed berries",
               "1 tbsp seeds", "Honey (1 tsp)"],
              "Layer yogurt, oats (soaked overnight or cooked) and berries. Top with seeds and a drizzle of honey."),
            R("Spinach & Ricotta Stuffed Shells", 520, 30, 62, 18,
              ["60 g dry wholewheat shells", "120 g ricotta (light)", "100 g spinach",
               "200 g passata", "Parmesan, garlic, nutmeg"],
              "Cook the shells. Mix ricotta, wilted spinach, garlic and nutmeg. Stuff the shells, top with passata and parmesan and bake 20 min at 190 °C."),
        ],
        "Summer": [
            R("Caprese Chickpea Quinoa Bowl", 520, 24, 64, 18,
              ["120 g chickpeas", "60 g dry quinoa", "100 g mozzarella (light)",
               "Cherry tomatoes, basil", "Balsamic, olive oil"],
              "Warm the chickpeas. Mix with quinoa, tomatoes and torn mozzarella. Dress with basil, balsamic and oil."),
            R("Halloumi & Watermelon Couscous", 540, 30, 56, 22,
              ["100 g halloumi", "60 g dry wholewheat couscous", "150 g watermelon",
               "Cucumber, mint, lemon", "1 tsp olive oil"],
              "Grill halloumi until golden. Prepare couscous with boiling water. Toss with watermelon, cucumber, mint and lemon. Top with halloumi."),
            R("Egg & Quinoa Tabbouleh", 480, 28, 50, 18,
              ["2 eggs + 1 egg white", "60 g dry quinoa", "Parsley, mint, tomato",
               "Lemon, olive oil, cucumber"],
              "Boil the eggs for 9 min and cool. Mix cooked quinoa with chopped herbs, tomato and cucumber. Dress with lemon and oil. Top with halved eggs."),
            R("Cottage Cheese Berry Pancakes", 460, 36, 50, 12,
              ["3 eggs", "150 g cottage cheese", "40 g oats (blended)",
               "120 g berries", "Cinnamon"],
              "Blend eggs, cottage cheese and oats. Cook small pancakes in a non-stick pan. Serve with berries and cinnamon."),
        ],
        "Autumn": [
            R("Mushroom & Lentil Shepherd's Pie", 540, 30, 70, 14,
              ["80 g dry green lentils", "200 g mushrooms", "150 g potato",
               "100 g carrot and peas", "Thyme, onion, vegetable stock"],
              "Cook lentils and sauté the mushrooms with onion and thyme. Add stock and vegetables. Top with mashed potato and bake at 200 °C for 20 min."),
            R("Shakshuka with Feta & Wholegrain Bread", 480, 28, 46, 20,
              ["3 eggs", "400 g chopped tomatoes", "1 pepper and 1 onion",
               "40 g feta", "2 slices wholegrain bread"],
              "Soften pepper and onion, add tomatoes and spices and simmer 10 min. Make 3 wells, crack in the eggs, cover and cook 6 min. Top with feta and serve with bread."),
            R("Paneer & Squash Traybake with Couscous", 580, 36, 64, 20,
              ["120 g paneer", "150 g butternut squash", "60 g dry wholewheat couscous",
               "Red onion, chickpeas 80 g", "Smoked paprika, cumin"],
              "Toss squash, onion and chickpeas with spices and roast at 200 °C for 25 min. Add paneer for the last 10 min. Serve on couscous."),
            R("Pumpkin & Chickpea Curry with Rice", 550, 22, 80, 14,
              ["150 g chickpeas", "150 g pumpkin", "60 g dry basmati rice",
               "Coconut milk 60 ml (light)", "Garam masala, ginger"],
              "Fry spices with ginger. Add pumpkin, tomatoes and light coconut milk and simmer 20 min. Stir in chickpeas. Serve with rice."),
        ],
    },
    "vegan": {
        "Winter": [
            R("Tofu & Root Veg Curry with Rice", 540, 30, 72, 14,
              ["180 g firm tofu", "150 g sweet potato and carrot", "60 g dry basmati rice",
               "Light coconut milk 60 ml", "Curry paste, ginger"],
              "Press and cube tofu, then pan-fry until golden. Simmer vegetables in curry paste and coconut milk for 20 min. Add tofu and serve with rice."),
            R("Lentil Bolognese with Wholewheat Pasta", 580, 30, 80, 10,
              ["80 g dry red lentils", "70 g dry wholewheat spaghetti", "200 g passata",
               "Carrot, celery, onion", "Garlic, oregano, basil"],
              "Sauté the vegetables, add lentils, passata and 300 ml water. Simmer 20 min. Serve over cooked pasta with basil."),
            R("Tempeh & Kale Grain Bowl", 520, 34, 58, 18,
              ["150 g tempeh", "60 g dry farro or brown rice", "100 g kale",
               "Tahini 1 tbsp, lemon", "Soy sauce (reduced salt), maple (1 tsp)"],
              "Slice and pan-fry tempeh with soy and maple until crisp. Massage kale with lemon. Serve on grains with tahini dressing."),
            R("Chickpea & Sweet Potato Stew", 500, 22, 76, 12,
              ["150 g chickpeas", "150 g sweet potato", "200 g chopped tomatoes",
               "Spinach 60 g", "Cumin, smoked paprika, garlic"],
              "Sauté onion and garlic with spices. Add sweet potato, tomatoes and 200 ml water. Simmer 20 min, then add chickpeas and spinach."),
        ],
        "Spring": [
            R("Tofu & Asparagus Noodle Stir-fry", 520, 32, 64, 14,
              ["180 g firm tofu", "100 g asparagus", "60 g dry wholewheat noodles",
               "Reduced-salt soy, ginger, garlic", "Sesame seeds"],
              "Pan-fry tofu until crisp. Stir-fry asparagus 3 min, add cooked noodles and sauce. Return tofu and top with sesame."),
            R("Green Lentil & Pea Salad", 480, 26, 58, 12,
              ["80 g dry green lentils", "100 g peas", "Cucumber, radish, spring onion",
               "Lemon, Dijon, olive oil", "Mint"],
              "Cook lentils and cool. Mix with peas and vegetables. Dress with lemon, mustard and oil. Scatter mint on top."),
            R("Chickpea Smash on Sourdough", 480, 24, 62, 14,
              ["150 g chickpeas", "2 slices sourdough", "Avocado 40 g",
               "Lemon, chilli flakes", "Radish, rocket"],
              "Smash chickpeas with lemon and a little oil. Spread on toasted sourdough with sliced avocado, rocket, radish and chilli."),
            R("Tempeh Pesto Pasta", 560, 32, 66, 18,
              ["120 g tempeh", "70 g dry wholewheat pasta", "Green pesto 2 tbsp (dairy-free)",
               "Peas 60 g, spinach", "Lemon zest"],
              "Crumble and fry tempeh until golden. Cook pasta, add peas for the last 2 min. Toss with pesto, spinach and tempeh. Finish with lemon zest."),
        ],
        "Summer": [
            R("Chickpea & Cucumber Quinoa Salad", 500, 24, 64, 14,
              ["150 g chickpeas", "60 g dry quinoa", "Cucumber, tomato, red onion",
               "Parsley, mint", "Lemon, olive oil"],
              "Mix cooked quinoa and chickpeas with chopped vegetables and herbs. Dress with lemon and oil."),
            R("Tofu Fajita Bowl", 520, 32, 62, 14,
              ["180 g firm tofu", "60 g dry brown rice", "1 pepper and 1 onion",
               "Black beans 60 g", "Lime, coriander, fajita spice"],
              "Cube tofu, toss in spice and pan-fry until golden. Cook peppers and onion. Serve on rice with beans, lime and coriander."),
            R("Edamame & Soba Noodle Salad", 520, 30, 68, 12,
              ["100 g edamame (shelled)", "60 g dry soba noodles", "Carrot, cucumber, spring onion",
               "Reduced-salt soy, rice vinegar, ginger", "Sesame"],
              "Cook soba and rinse cold. Toss with edamame and vegetables. Dress with soy, vinegar, ginger and sesame."),
            R("Lentil & Tomato Gazpacho with Tofu Croutons", 460, 28, 58, 12,
              ["80 g cooked lentils", "400 g ripe tomatoes", "Cucumber, pepper, garlic",
               "100 g firm tofu (cubed, baked)", "Sherry vinegar, olive oil"],
              "Blend tomatoes, cucumber, pepper, garlic and lentils until smooth. Chill. Top with baked tofu cubes and a drizzle of oil."),
        ],
        "Autumn": [
            R("Lentil & Mushroom Shepherd's Pie", 540, 28, 74, 12,
              ["80 g dry green lentils", "200 g mushrooms", "150 g potato",
               "Carrot, peas, onion, thyme", "Vegetable stock 300 ml"],
              "Cook lentils. Sauté mushrooms, onion and thyme, then add lentils, stock and vegetables. Top with mashed potato and bake 20 min at 200 °C."),
            R("Tofu & Apple Slaw Wrap", 470, 28, 52, 16,
              ["180 g firm tofu", "1 wholewheat wrap", "Red cabbage, apple, carrot",
               "Hummus 2 tbsp", "Lime, Dijon"],
              "Pan-fry tofu strips with spice. Toss shredded cabbage, apple and carrot with lime and mustard. Fill the wrap with hummus, slaw and tofu."),
            R("Three-Bean Chilli with Brown Rice", 560, 30, 88, 8,
              ["80 g kidney beans", "80 g black beans", "80 g chickpeas",
               "Chopped tomatoes 400 g", "60 g dry brown rice"],
              "Sauté onion, garlic and chilli spices. Add tomatoes and beans and simmer 25 min. Serve on cooked rice."),
            R("Roast Squash & Chickpea Farro", 520, 22, 76, 14,
              ["150 g butternut squash", "150 g chickpeas", "60 g dry farro",
               "Kale 60 g", "Sage, lemon, olive oil"],
              "Roast squash and chickpeas with sage and oil at 200 °C for 25 min. Cook farro and toss with kale, lemon and the roasted vegetables."),
        ],
    },
}


def season_of(month):
    for name, (_, _, months) in SEASONS.items():
        if month in months:
            return name


def mondays_2027():
    start = dt.date(2027, 1, 4)  # Monday of the first full week of 2027
    return [start + dt.timedelta(days=7 * i) for i in range(52)]


# ---------- drawing helpers ----------

class BrandCanvas(canvas.Canvas):
    """Canvas that adds the Willness footer to every page except the cover."""
    footer = BRAND
    _page_count = 0

    def showPage(self):
        self._page_count += 1
        if self._page_count > 1:
            self.saveState()
            self.setFont("Body-Bold", 8)
            self.setFillColor(SOFT)
            self.drawCentredString(W / 2, 22, self.footer)
            self.drawImage(LOGO_PATH, 40, 10, width=52, height=28.9, mask="auto")
            self.restoreState()
        super().showPage()


def wrap(text, font, size, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
        candidate = word if not line else line + " " + word
        if stringWidth(candidate, font, size) <= max_width:
            line = candidate
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def para(c, text, x, y, width, font="Body", size=11, leading=None, color=INK):
    leading = leading or size * 1.35
    c.setFont(font, size)
    c.setFillColor(color)
    for line in wrap(text, font, size, width):
        c.drawString(x, y, line)
        y -= leading
    return y


def centred_quote(c, text, cx, y_top, max_width, size=13, color=INK):
    c.setFillColor(color)
    c.setFont("Serif-Italic", size)
    y = y_top
    for line in wrap(text, "Serif-Italic", size, max_width):
        c.drawCentredString(cx, y, line)
        y -= size + 5
    return y


def header(c, ed, title, sub=None, max_w=W - 80):
    c.setFillColor(HexColor(ed["main"]))
    c.rect(0, H - 104, W, 104, stroke=0, fill=1)
    # diagonal sport stripe
    c.setFillColor(HexColor("#2B2B2B"))
    p = c.beginPath()
    p.moveTo(W - 230, H - 104); p.lineTo(W - 150, H - 104); p.lineTo(W - 250, H); p.lineTo(W - 330, H)
    p.close(); c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(HexColor(ed["tint"]))
    p = c.beginPath()
    p.moveTo(W - 150, H - 104); p.lineTo(W - 138, H - 104); p.lineTo(W - 238, H); p.lineTo(W - 250, H)
    p.close(); c.drawPath(p, stroke=0, fill=1)
    text = title.upper()
    size = 24
    while stringWidth(text, "Display", size) > max_w - 260 and size > 12:
        size -= 1
    c.setFillColor(white)
    c.setFont("Display", size)
    c.drawString(40, H - 60, text)
    if sub:
        c.setFont("Body-Bold", 12)
        c.drawString(40, H - 82, sub)


def pill(c, x, y, text, colour):
    width = stringWidth(text, "Body-Bold", 10) + 20
    c.setFillColor(HexColor(colour))
    c.roundRect(x, y, width, 20, 10, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Body-Bold", 10)
    c.drawString(x + 10, y + 6, text)


def tick(c, ed, x, y, size=13, kind="check", name=None):
    c.acroForm.checkbox(name=name or uid("cb"), tooltip=kind, x=x, y=y, size=size,
                        buttonStyle=kind, borderColor=HexColor(ed["main"]), fillColor=white,
                        textColor=HexColor(ed["main"]), borderWidth=1, forceBorder=True, checked=False)


def field(c, x, y, w, h=15, size=10, name=None):
    c.acroForm.textfield(name=name or uid("tf"), tooltip="Type here", x=x, y=y, width=w, height=h,
                         borderStyle="underlined", borderWidth=0.6, borderColor=GRID,
                         textColor=INK, fontName="Helvetica", fontSize=size, forceBorder=True)


def box_field(c, x, y, w, h, name=None):
    c.acroForm.textfield(name=name or uid("area"), tooltip="Type here", x=x, y=y, width=w, height=h,
                         borderStyle="solid", borderWidth=0.6, borderColor=GRID, textColor=INK,
                         fontName="Helvetica", fontSize=10, fieldFlags="multiline", forceBorder=True)


def dotted(c):
    c.setFillColor(GRID)
    for x in range(40, int(W - 30), 16):
        for y in range(int(H - 130), 60, -16):
            c.circle(x, y, 0.8, stroke=0, fill=1)


# ---------- artwork (cartoon style) ----------

def leaf(c, x, y, s, col):
    c.saveState()
    c.setFillColor(HexColor(col))
    p = c.beginPath()
    p.moveTo(x, y)
    p.curveTo(x - 0.45 * s, y + 0.5 * s, x - 0.15 * s, y + 1.15 * s, x + 0.5 * s, y + 1.3 * s)
    p.curveTo(x + 1.05 * s, y + 1.1 * s, x + 1.35 * s, y + 0.5 * s, x, y)
    c.drawPath(p, fill=1, stroke=0)
    c.setStrokeColor(white)
    c.setLineWidth(max(1, s * 0.05))
    c.line(x, y, x + 0.5 * s, y + 1.15 * s)
    c.restoreState()


def carrot(c, x, y, s, col):
    c.saveState()
    c.setFillColor(HexColor(col))
    p = c.beginPath()
    p.moveTo(x - 0.5 * s, y + 1.0 * s)
    p.lineTo(x + 0.5 * s, y + 1.0 * s)
    p.lineTo(x, y)
    p.close()
    c.drawPath(p, fill=1, stroke=0)
    c.setStrokeColor(HexColor("#B85A14"))
    c.setLineWidth(max(1, s * 0.04))
    c.line(x - 0.2 * s, y + 0.6 * s, x + 0.15 * s, y + 0.7 * s)
    c.line(x - 0.1 * s, y + 0.35 * s, x + 0.08 * s, y + 0.4 * s)
    c.restoreState()
    leaf(c, x - 0.12 * s, y + 1.0 * s, 0.45 * s, "#2E8B57")
    leaf(c, x + 0.12 * s, y + 1.0 * s, 0.45 * s, "#3FA06A")


def drumstick(c, x, y, s, col):
    c.saveState()
    c.setFillColor(HexColor(col))
    c.circle(x, y + 0.75 * s, 0.6 * s, stroke=0, fill=1)
    c.setStrokeColor(HexColor("#F3E3D0"))
    c.setLineWidth(0.22 * s)
    c.setLineCap(1)
    c.line(x + 0.35 * s, y + 0.35 * s, x + 1.05 * s, y - 0.05 * s)
    c.setFillColor(HexColor("#F3E3D0"))
    c.circle(x + 1.1 * s, y - 0.1 * s, 0.17 * s, stroke=0, fill=1)
    c.circle(x + 1.2 * s, y + 0.1 * s, 0.17 * s, stroke=0, fill=1)
    c.restoreState()


def dumbbell(c, x, y, s, col):
    c.saveState()
    c.setFillColor(HexColor(col))
    c.roundRect(x - 0.62 * s, y - 0.08 * s, 1.24 * s, 0.16 * s, 0.04 * s, stroke=0, fill=1)
    for sign in (-1, 1):
        cx = x + sign * 0.62 * s
        c.roundRect(cx - 0.1 * s if sign > 0 else cx - 0.2 * s, y - 0.38 * s, 0.3 * s, 0.76 * s, 0.07 * s,
                    stroke=0, fill=1)
        c.roundRect(cx + 0.24 * s if sign > 0 else cx - 0.46 * s, y - 0.22 * s, 0.14 * s, 0.44 * s,
                    0.04 * s, stroke=0, fill=1)
    c.restoreState()


def steak(c, x, y, s, col):
    """Cartoon steak: red meat with a cream fat rim and marbling."""

    def outline(k):
        p = c.beginPath()
        p.moveTo(-0.8 * k * s, -0.1 * k * s)
        p.curveTo(-0.95 * k * s, 0.5 * k * s, -0.4 * k * s, 0.75 * k * s, 0, 0.6 * k * s)
        p.curveTo(0.45 * k * s, 0.8 * k * s, 0.95 * k * s, 0.5 * k * s, 0.85 * k * s, 0)
        p.curveTo(0.95 * k * s, -0.5 * k * s, 0.4 * k * s, -0.7 * k * s, 0, -0.55 * k * s)
        p.curveTo(-0.4 * k * s, -0.75 * k * s, -0.9 * k * s, -0.5 * k * s, -0.8 * k * s, -0.1 * k * s)
        p.close()
        return p

    c.saveState()
    c.translate(x, y)
    c.setFillColor(HexColor("#F7E3CF"))
    c.drawPath(outline(1.0), fill=1, stroke=0)
    c.setFillColor(HexColor(col))
    c.drawPath(outline(0.86), fill=1, stroke=0)
    c.setStrokeColor(HexColor("#F7E3CF"))
    c.setLineWidth(max(1, s * 0.05))
    c.setLineCap(1)
    c.line(-0.4 * s, 0.1 * s, -0.1 * s, -0.2 * s)
    c.line(0.0, 0.25 * s, 0.35 * s, -0.02 * s)
    c.line(-0.3 * s, -0.3 * s, 0.12 * s, -0.4 * s)
    c.restoreState()


def icon(c, kind, x, y, s, col):
    if kind == "leaf":
        leaf(c, x, y, s, col)
    elif kind == "carrot":
        carrot(c, x, y, s, col)
    elif kind == "steak":
        steak(c, x, y, s, col)
    else:
        drumstick(c, x, y, s, col)


# ---------- cartoon meal bowls ----------

def _ell(c, x, y, rx, ry, col):
    c.setFillColor(HexColor(col))
    c.ellipse(x - rx, y - ry, x + rx, y + ry, stroke=0, fill=1)


def _dot(c, x, y, r, col):
    c.setFillColor(HexColor(col))
    c.circle(x, y, r, stroke=0, fill=1)


def _box(c, x, y, w, h, col):
    c.setFillColor(HexColor(col))
    c.roundRect(x - w / 2, y - h / 2, w, h, min(w, h) * 0.3, stroke=0, fill=1)


def meal_art(c, recipe, ed, cx, cy, s):
    """Draw a smiling cartoon bowl. Contents are picked from the recipe text."""
    t = (recipe["name"] + " " + " ".join(recipe["ing"])).lower()

    def has(*words):
        return any(w in t for w in words)

    main = HexColor(ed["main"])
    # bowl body
    p = c.beginPath()
    p.moveTo(cx - s, cy)
    p.curveTo(cx - s, cy - 0.9 * s, cx - 0.5 * s, cy - 1.0 * s, cx, cy - 1.0 * s)
    p.curveTo(cx + 0.5 * s, cy - 1.0 * s, cx + s, cy - 0.9 * s, cx + s, cy)
    p.close()
    c.saveState()
    c.setFillColor(white)
    c.setStrokeColor(main)
    c.setLineWidth(max(1.5, s * 0.06))
    c.drawPath(p, fill=1, stroke=1)
    c.restoreState()
    # rim and food base
    base = "#F4EFE3"
    if has("rice", "risotto"):
        base = "#F5EBD3"
    elif has("quinoa"):
        base = "#E9D9A6"
    elif has("pasta", "orzo", "shell", "spaghetti", "noodle", "soba", "bolognese"):
        base = "#F2D27A"
    elif has("bread", "sourdough", "toast", "wrap", "pancake", "couscous", "bulgur", "farro", "barley"):
        base = "#D9A366"
    c.saveState()
    c.setFillColor(HexColor(base))
    c.setStrokeColor(main)
    c.setLineWidth(max(1, s * 0.04))
    c.ellipse(cx - s, cy - 0.2 * s, cx + s, cy + 0.4 * s, stroke=1, fill=1)
    c.restoreState()

    # protein (one) at centre
    px, py = cx, cy + 0.25 * s
    if has("chicken"):
        _ell(c, px - 0.12 * s, py, 0.24 * s, 0.17 * s, "#C8773A")
        _dot(c, px + 0.16 * s, py - 0.02 * s, 0.07 * s, "#FFF6E5")
    elif has("beef", "steak", "mince") and not has("turkey"):
        _box(c, px, py, 0.55 * s, 0.34 * s, "#8B3E2F")
        c.setStrokeColor(HexColor("#F3D9C4"))
        c.setLineWidth(max(1, s * 0.03))
        c.line(px - 0.15 * s, py + 0.05 * s, px + 0.1 * s, py - 0.05 * s)
    elif has("turkey"):
        _box(c, px, py, 0.55 * s, 0.34 * s, "#D08B4E")
    elif has("pork"):
        _box(c, px, py, 0.55 * s, 0.34 * s, "#E08E7A")
    elif has("salmon", "cod", "tuna"):
        col = "#F4875B" if has("salmon") else ("#E9EEF2" if has("cod") else "#D9685A")
        _ell(c, px, py, 0.32 * s, 0.16 * s, col)
        p2 = c.beginPath()
        p2.moveTo(px + 0.3 * s, py)
        p2.lineTo(px + 0.48 * s, py + 0.14 * s)
        p2.lineTo(px + 0.48 * s, py - 0.14 * s)
        p2.close()
        c.setFillColor(HexColor(col))
        c.drawPath(p2, fill=1, stroke=0)
        _dot(c, px - 0.18 * s, py + 0.04 * s, 0.03 * s, "#2B2B2B")
    elif has("egg"):
        for dx in (-0.2, 0.2):
            _ell(c, px + dx * s, py, 0.2 * s, 0.16 * s, "#FFFFFF")
            _dot(c, px + dx * s, py, 0.08 * s, "#F5B82E")
    elif has("tofu", "tempeh"):
        _box(c, px, py, 0.4 * s, 0.4 * s, "#FFF4D6")
    elif has("paneer", "halloumi", "feta", "ricotta", "mozzarella", "cottage"):
        _box(c, px, py, 0.42 * s, 0.34 * s, "#FFF0B3")
        _dot(c, px - 0.1 * s, py + 0.04 * s, 0.03 * s, "#E8CF7A")
    elif has("chickpea", "lentil", "bean", "edamame"):
        for i in range(7):
            _dot(c, px + (i % 4 - 1.5) * 0.12 * s, py + (i // 4 - 0.5) * 0.12 * s, 0.06 * s, "#D9A441")
    elif has("yogurt"):
        _ell(c, px, py, 0.38 * s, 0.2 * s, "#FFFFFF")

    # up to two vegetables on the sides
    spots = [(-0.55, 0.42), (0.55, 0.45)]
    veg = []
    if has("tomato"):
        veg.append("tomato")
    if has("spinach", "kale", "greens", "cavolo", "rocket", "lettuce", "gem", "green beans",
           "asparagus", "broccoli", "cucumber", "mint", "parsley", "basil", "coriander", "dill", "pea"):
        veg.append("greens")
    if has("carrot", "squash", "pumpkin", "sweet potato", "parsnip"):
        veg.append("orange")
    if has("pepper"):
        veg.append("pepper")
    if has("berr"):
        veg.append("berries")
    if has("corn"):
        veg.append("corn")
    if has("mushroom"):
        veg.append("mushroom")
    if has("apple"):
        veg.append("apple")
    for kind, (dx, dy) in zip(veg[:2], spots):
        x, y = cx + dx * s, cy + dy * s
        if kind == "tomato":
            _dot(c, x, y, 0.14 * s, "#E0463B")
            leaf(c, x, y + 0.1 * s, 0.22 * s, "#2E8B57")
        elif kind == "greens":
            leaf(c, x - 0.05 * s, y - 0.05 * s, 0.32 * s, "#3FA06A")
            leaf(c, x + 0.1 * s, y - 0.02 * s, 0.26 * s, "#2E8B57")
        elif kind == "orange":
            for k in range(3):
                _dot(c, x + (k - 1) * 0.14 * s, y + (k % 2) * 0.06 * s, 0.09 * s, "#F28C28")
        elif kind == "pepper":
            _box(c, x, y, 0.3 * s, 0.24 * s, "#E53935")
        elif kind == "berries":
            for k in range(4):
                _dot(c, x + (k % 2 - 0.5) * 0.14 * s, y + (k // 2 - 0.5) * 0.14 * s, 0.07 * s,
                     "#7E57C2" if k % 2 else "#D81B60")
        elif kind == "corn":
            for k in range(3):
                _dot(c, x + (k - 1) * 0.12 * s, y, 0.08 * s, "#F4C430")
        elif kind == "mushroom":
            _ell(c, x, y + 0.03 * s, 0.16 * s, 0.1 * s, "#D7B99A")
            _box(c, x, y - 0.07 * s, 0.07 * s, 0.1 * s, "#F5EBD9")
        elif kind == "apple":
            _dot(c, x, y, 0.14 * s, "#E53935")
            leaf(c, x + 0.03 * s, y + 0.12 * s, 0.14 * s, "#2E8B57")

    # face on the bowl body and cheeks
    c.saveState()
    c.setFillColor(HexColor("#2B2B2B"))
    c.circle(cx - 0.36 * s, cy - 0.5 * s, 0.07 * s, stroke=0, fill=1)
    c.circle(cx + 0.36 * s, cy - 0.5 * s, 0.07 * s, stroke=0, fill=1)
    c.setStrokeColor(HexColor("#2B2B2B"))
    c.setLineWidth(max(1, s * 0.04))
    c.arc(cx - 0.22 * s, cy - 0.78 * s, cx + 0.22 * s, cy - 0.34 * s, 200, 140)
    c.restoreState()
    _dot(c, cx - 0.6 * s, cy - 0.6 * s, 0.09 * s, "#F8A5A5")
    _dot(c, cx + 0.6 * s, cy - 0.6 * s, 0.09 * s, "#F8A5A5")


# ---------- pages ----------

def cover(c, ed, key):
    main = HexColor(ed["main"])
    tint = HexColor(ed["tint"])
    ink = HexColor("#2B2B2B")
    c.setFillColor(main)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    # diagonal speed stripes
    c.setFillColor(tint)
    for i in range(7):
        x0 = -200 + i * 90
        p = c.beginPath()
        p.moveTo(x0, 0); p.lineTo(x0 + 34, 0); p.lineTo(x0 + 34 + 620, H); p.lineTo(x0 + 620, H)
        p.close(); c.drawPath(p, stroke=0, fill=1)
    # solid black base band with the title
    c.setFillColor(ink)
    c.rect(0, 0, W, 300, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Display", 58)
    c.drawString(40, 218, "FIT PLANNER")
    c.setFillColor(main)
    c.setFont("Display", 58)
    c.drawString(40, 146, "2027")
    c.setFillColor(white)
    c.setFont("Body-Bold", 15)
    c.drawString(40, 112, "GYM  ·  MEAL PREP  ·  SEASONAL RECIPES  ·  TICK & TRACK")
    c.setFont("Body", 11)
    c.drawString(40, 84, "Print at 100 % on A4 or US Letter, or type into the fields in any PDF viewer.")
    # logo on a white card, top-left
    c.setFillColor(white)
    c.roundRect(40, H - 210, 330, 160, 22, stroke=0, fill=1)
    c.drawImage(LOGO_PATH, 58, H - 196, width=294, height=128, mask="auto")
    # edition badge
    pill_w = stringWidth(ed["title"].upper(), "Display", 17) + 36
    c.setFillColor(ink)
    c.roundRect(40, H - 260, pill_w, 34, 17, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Display", 17)
    c.drawString(58, H - 249, ed["title"].upper())
    icon(c, ed["icon"], W - 200, H - 360, 150, "#FFFFFF")
    c.setFillColor(white)
    c.setFont("Body-Bold", 13)
    c.drawRightString(W - 40, 262, "142 PAGES  ·  A4  ·  FILLABLE")
    c.showPage()


def howto(c, ed):
    header(c, ed, "How to use this planner", "Read this first. It takes two minutes.")
    steps = [
        "Your edition: green = vegetarian, orange = vegan, red = meat lovers. Each edition has recipes that match its diet.",
        "Print at 100 % on A4, or open the PDF in a viewer and click any field to type.",
        "Tick (✓) = done.  Cross (✗) = missed or skipped. Be honest. It is how you improve.",
        "Recipes are grouped by season (Winter, Spring, Summer, Autumn). Repeat any recipe as often as you like.",
        "Each weekly meal page suggests two recipes from the current season. Use them, swap them or ignore them.",
        "Macros are approximate per serving. Check them with a tracking app, and talk to a doctor or registered dietitian if you have a health condition.",
    ]
    y = H - 140
    for i, s in enumerate(steps, 1):
        c.setFillColor(HexColor(ed["main"]))
        c.circle(62, y + 4, 11, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Body-Bold", 11)
        c.drawCentredString(62, y + 0.5, str(i))
        y = para(c, s, 84, y, W - 130, size=12, leading=16) - 14
    c.setFillColor(INK)
    c.setFont("Serif-Bold", 16)
    c.drawString(40, 270, "Legend")
    tick(c, ed, 40, 226, size=18, kind="check")
    c.setFont("Body", 12)
    c.drawString(66, 230, "Done")
    tick(c, ed, 140, 226, size=18, kind="cross")
    c.drawString(166, 230, "Missed or skipped")
    c.showPage()


def profile(c, ed):
    header(c, ed, "My profile and goals", "Fill this in once. Come back to it every month.")
    rows = ["Name", "Start date", "Height (cm)", "Starting weight (kg)", "Goal weight (kg)",
            "Target date", "Training days per week", "Equipment I have", "Allergies or dislikes"]
    y = H - 150
    for label in rows:
        c.setFillColor(INK)
        c.setFont("Body-Bold", 12)
        c.drawString(40, y, label)
        field(c, 230, y - 4, 325, h=18, size=11)
        y -= 38
    c.setFillColor(INK)
    c.setFont("Body-Bold", 12)
    c.drawString(40, y - 10, "My 'why'")
    box_field(c, 40, 90, W - 80, y - 110)
    c.showPage()


def progress(c, ed):
    header(c, ed, "Progress tracker", "Log once a week, or every two weeks if that feels better.")
    cols = [("Date", 40, 95), ("Weight (kg)", 135, 85), ("Waist (cm)", 220, 85),
            ("Body fat %", 305, 85), ("Notes", 390, 165)]
    y0 = H - 140
    c.setFont("Body-Bold", 11)
    c.setFillColor(HexColor(ed["tint"]))
    c.rect(40, y0 - 6, W - 80, 22, stroke=0, fill=1)
    c.setFillColor(INK)
    for label, x, _ in cols:
        c.drawString(x + 6, y0, label)
    for r in range(18):
        y = y0 - 30 - r * 33
        c.setStrokeColor(GRID)
        c.line(40, y - 6, W - 40, y - 6)
        for _, x, w in cols:
            field(c, x + 4, y - 4, w - 8, h=16, size=10)
    c.showPage()


def season_overview(c, ed, key, season):
    colour, tint, _ = SEASONS[season]
    header(c, ed, f"{season} meals", "Four recipes per season. Repeat them as often as you need.")
    recipes = RECIPES[key][season]
    for i, r in enumerate(recipes):
        top = H - 120 - i * 165
        c.setFillColor(HexColor(ed["tint"]))
        c.roundRect(40, top - 150, W - 80, 150, 12, stroke=0, fill=1)
        c.setFillColor(HexColor(colour))
        c.roundRect(40, top - 150, 8, 150, 4, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("Serif-Bold", 17)
        c.drawString(62, top - 26, r["name"])
        c.setFillColor(HexColor(ed["main"]))
        c.setFont("Body-Bold", 11)
        c.drawString(62, top - 46,
                     f"≈ {r['kcal']} kcal  ·  {r['p']} g protein  ·  {r['c']} g carbs  ·  {r['f']} g fat  (per serving)")
        para(c, "  ·  ".join(r["ing"]), 62, top - 66, 290, size=11.5, leading=16)
        meal_art(c, r, ed, 425, top - 92, 30)
        tick(c, ed, W - 100, top - 40, size=14, kind="check")
        c.setFillColor(INK)
        c.setFont("Body", 10)
        c.drawString(W - 78, top - 36, "Tried it")
        tick(c, ed, W - 100, top - 70, size=14, kind="cross")
        c.drawString(W - 78, top - 66, "Skip")
        c.setFont("Body", 10)
        c.drawString(62, top - 138, "Rating (1–10)")
        field(c, 140, top - 140, 60, h=14, size=10)
    c.showPage()


def recipe_card(c, ed, key, season, r):
    colour, _, _ = SEASONS[season]
    header(c, ed, r["name"], f"{season}  ·  {ed['title']}", max_w=W - 190)
    meal_art(c, r, ed, W - 80, H - 44, 26)
    stats = [(f"{r['kcal']}", "kcal"), (f"{r['p']} g", "protein"), (f"{r['c']} g", "carbs"), (f"{r['f']} g", "fat")]
    bw = (W - 80 - 30) / 4
    for i, (val, lbl) in enumerate(stats):
        x = 40 + i * (bw + 10)
        c.setFillColor(HexColor(ed["tint"]))
        c.roundRect(x, H - 175, bw, 56, 10, stroke=0, fill=1)
        c.setFillColor(HexColor(colour if lbl != "kcal" else ed["main"]))
        c.setFont("Serif-Bold", 20)
        c.drawCentredString(x + bw / 2, H - 146, val)
        c.setFillColor(SOFT)
        c.setFont("Body", 10)
        c.drawCentredString(x + bw / 2, H - 165, lbl)
    c.setFillColor(INK)
    c.setFont("Serif-Bold", 16)
    c.drawString(40, H - 210, "Ingredients")
    y = H - 232
    for item in r["ing"]:
        c.setFillColor(HexColor(ed["main"]))
        c.circle(46, y + 4, 2.5, stroke=0, fill=1)
        y = para(c, item, 58, y, W - 110, size=12.5, leading=17) - 4
    c.setFillColor(INK)
    c.setFont("Serif-Bold", 16)
    c.drawString(40, y - 14, "Method")
    y = para(c, r["method"], 40, y - 36, W - 80, size=12.5, leading=18)
    base = 150
    tick(c, ed, 40, base, size=16, kind="check")
    c.setFillColor(INK)
    c.setFont("Body", 11)
    c.drawString(62, base + 3, "Made it, I'll repeat it")
    tick(c, ed, 230, base, size=16, kind="cross")
    c.drawString(252, base + 3, "Not for me")
    c.drawString(390, base + 3, "Rating (1–10)")
    field(c, 470, base + 1, 70, h=16, size=10)
    c.setFont("Body-Bold", 11)
    c.drawString(40, 120, "Adjustments I made")
    box_field(c, 40, 54, W - 80, 66)
    c.showPage()


def monthly_review(c, ed, m):
    header(c, ed, f"{MONTH_NAMES[m - 1]} review", "2027")
    centred_quote(c, MONTH_QUOTES[m - 1], W / 2, H - 150, W - 140, size=15, color=HexColor(ed["main"]))
    labels = [("Wins this month", 90), ("What got in the way", 90), ("Next month's focus", 60)]
    y = H - 200
    for label, h in labels:
        c.setFillColor(INK)
        c.setFont("Body-Bold", 12)
        c.drawString(40, y, label)
        box_field(c, 40, y - 14 - h, W - 80, h)
        y = y - 14 - h - 30
    c.setFillColor(INK)
    c.setFont("Body-Bold", 12)
    c.drawString(40, y, "Weeks: tick = plan kept, cross = plan missed")
    y -= 24
    for w in range(1, 6):
        c.setFont("Body", 11)
        c.setFillColor(INK)
        c.drawString(40, y + 3, f"Week {w}")
        tick(c, ed, 120, y, size=14, kind="check")
        cross_label_x = 146
        tick(c, ed, 200, y, size=14, kind="cross")
        c.drawString(cross_label_x + 60, y + 3, "")
        field(c, 230, y, 325, h=16, size=10)
        y -= 30
    c.setFont("Body", 10)
    c.setFillColor(SOFT)
    c.drawString(40, 60, "Overall rating for the month (1–10):")
    field(c, 240, 56, 60, h=16, size=10)
    c.showPage()


def gym_week(c, ed, n, mon):
    sun = mon + dt.timedelta(days=6)
    season = season_of(mon.month)
    colour, tint, _ = SEASONS[season]
    header(c, ed, f"Week {n} of 52", f"{mon.day} {mon:%b} to {sun.day} {sun:%b %Y}")
    pill(c, W - 40 - (stringWidth(season, "Body-Bold", 10) + 20), H - 60, season, colour)
    quote = WEEK_QUOTES[(n - 1) % len(WEEK_QUOTES)]
    c.setFillColor(HexColor(tint))
    c.roundRect(40, H - 150, W - 80, 40, 10, stroke=0, fill=1)
    centred_quote(c, quote, W / 2, H - 134, W - 120, size=12, color=HexColor(colour))

    # Gym table
    cols = {"day": 40, "work": 130, "time": 330, "tick": 396, "cross": 428, "notes": 458}
    head_y = H - 172
    c.setFillColor(INK)
    c.setFont("Body-Bold", 10)
    c.drawString(cols["day"], head_y, "Day")
    c.drawString(cols["work"], head_y, "Workout / activity")
    c.drawString(cols["time"], head_y, "Min")
    c.drawString(cols["tick"], head_y, "✓")
    c.drawString(cols["cross"], head_y, "✗")
    c.drawString(cols["notes"], head_y, "Notes")
    row_h = 40
    for d in range(7):
        day = mon + dt.timedelta(days=d)
        y = head_y - 10 - (d + 1) * row_h
        c.setStrokeColor(GRID)
        c.line(40, y, W - 40, y)
        c.setFillColor(INK)
        c.setFont("Body-Bold", 11)
        c.drawString(cols["day"], y + 16, f"{day:%a} {day.day}")
        field(c, cols["work"], y + 12, 190, h=16, size=11)
        field(c, cols["time"], y + 12, 52, h=16, size=10)
        tick(c, ed, cols["tick"] + 4, y + 11, size=14, kind="check")
        tick(c, ed, cols["cross"] + 4, y + 11, size=14, kind="cross")
        field(c, cols["notes"], y + 12, 97, h=16, size=9)

    # Habits: two boxes per day (tick, cross)
    hb_top = head_y - 10 - 7 * row_h - 30
    c.setFillColor(INK)
    c.setFont("Serif-Bold", 14)
    c.drawString(40, hb_top, "Daily habits")
    c.setFont("Body", 9)
    c.setFillColor(SOFT)
    c.drawString(40, hb_top - 14, "Tick = done, cross = missed")
    days = ["M", "T", "W", "T", "F", "S", "S"]
    habit_x0 = 230
    for d, lbl in enumerate(days):
        cx = habit_x0 + d * 44
        c.setFillColor(INK)
        c.setFont("Body-Bold", 10)
        c.drawCentredString(cx + 13, hb_top - 4, lbl)
    habits = ["Water 2 L", "Sleep 7–8 hours", "Steps or 30 min walk", "Stretch or mobility"]
    for h_i, hab in enumerate(habits):
        y = hb_top - 30 - h_i * 26
        c.setFillColor(INK)
        c.setFont("Body", 11.5)
        c.drawString(40, y + 2, hab)
        for d in range(7):
            x = habit_x0 + d * 44
            tick(c, ed, x, y - 2, size=12, kind="check")
            tick(c, ed, x + 18, y - 2, size=12, kind="cross")

    # Week goal and reflection
    c.setFillColor(INK)
    c.setFont("Body-Bold", 11)
    c.drawString(40, 210, "This week's goal")
    field(c, 160, 207, 395, h=16, size=10)
    c.drawString(40, 180, "Best moment")
    field(c, 160, 177, 395, h=16, size=10)
    c.drawString(40, 150, "What I'd change next week")
    field(c, 230, 147, 325, h=16, size=10)
    c.showPage()


def meal_week(c, ed, key, n, mon):
    sun = mon + dt.timedelta(days=6)
    season = season_of(mon.month)
    colour, tint, _ = SEASONS[season]
    header(c, ed, f"Week {n} meal plan", f"{mon.day} {mon:%b} to {sun.day} {sun:%b %Y}  ·  Prep and log")
    pill(c, W - 40 - (stringWidth(season, "Body-Bold", 10) + 20), H - 60, season, colour)
    recs = RECIPES[key][season]
    picks = [recs[(n - 1) % 4]["name"], recs[(n + 1) % 4]["name"]]
    c.setFillColor(HexColor(tint))
    c.roundRect(40, H - 150, W - 80, 36, 10, stroke=0, fill=1)
    c.setFillColor(HexColor(colour))
    c.setFont("Body-Bold", 11)
    c.drawString(52, H - 130, "Suggested this week:")
    c.setFillColor(INK)
    c.setFont("Body", 11)
    c.drawString(160, H - 130, f"{picks[0]}   ·   {picks[1]}")

    cols = [("Day", 40, 50), ("Breakfast", 90, 110), ("Lunch", 200, 110), ("Dinner", 310, 110),
            ("Snack", 420, 75), ("✓", 495, 30), ("✗", 525, 30)]
    head_y = H - 172
    c.setFillColor(INK)
    c.setFont("Body-Bold", 10)
    for label, x, _ in cols:
        c.drawString(x + 4, head_y, label)
    row_h = 40
    for d in range(7):
        day = mon + dt.timedelta(days=d)
        y = head_y - 10 - (d + 1) * row_h
        c.setStrokeColor(GRID)
        c.line(40, y, W - 40, y)
        c.setFillColor(INK)
        c.setFont("Body-Bold", 10)
        c.drawString(44, y + 16, f"{day:%a}")
        c.setFont("Body", 9)
        c.drawString(44, y + 5, f"{day.day} {day:%b}")
        for label, x, w in cols[1:5]:
            field(c, x + 2, y + 12, w - 6, h=16, size=10)
        tick(c, ed, 500, y + 11, size=13, kind="check")
        tick(c, ed, 530, y + 11, size=13, kind="cross")

    # Grocery list
    g_top = head_y - 10 - 7 * row_h - 26
    c.setFillColor(INK)
    c.setFont("Serif-Bold", 14)
    c.drawString(40, g_top, "Grocery list")
    c.setFont("Body", 9)
    c.setFillColor(SOFT)
    c.drawString(140, g_top + 1, "tick when bought")
    for i in range(9):
        y = g_top - 22 - i * 22
        tick(c, ed, 40, y - 3, size=12, kind="check")
        field(c, 62, y - 3, 280, h=15, size=10)
        tick(c, ed, 360, y - 3, size=12, kind="cross")
        c.setFillColor(SOFT)
        c.setFont("Body", 9)
        c.drawString(378, y, "not needed")
        c.setFillColor(INK)
    c.showPage()


def notes_page(c, ed, title):
    header(c, ed, title)
    dotted(c)
    c.showPage()


def build(key):
    ed = EDITIONS[key]
    path = os.path.join(HERE, ed["file"])
    c = BrandCanvas(path, pagesize=A4)
    c.footer = f"{BRAND}  ·  Fit Planner 2027  ·  {ed['title']}"
    c.setTitle(f"{BRAND} Fit Planner 2027 - {ed['title']}")
    c.setAuthor(BRAND)
    cover(c, ed, key)
    howto(c, ed)
    profile(c, ed)
    progress(c, ed)
    for season in SEASONS:
        season_overview(c, ed, key, season)
    for season in SEASONS:
        for r in RECIPES[key][season]:
            recipe_card(c, ed, key, season, r)
    for m in range(1, 13):
        monthly_review(c, ed, m)
    for n, mon in enumerate(mondays_2027(), 1):
        gym_week(c, ed, n, mon)
        meal_week(c, ed, key, n, mon)
    notes_page(c, ed, "Notes")
    notes_page(c, ed, "Ideas and reflections")
    c.save()
    print("Wrote", path)


if __name__ == "__main__":
    for k in EDITIONS:
        build(k)
