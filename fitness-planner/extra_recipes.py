"""Fifth recipe for each season and diet, used by the browser planners only.

The PDFs keep their original four per season (build_fitness.py). Macros are
estimates per serving, as on the other recipe cards.
"""


def R(name, kcal, p, c, f, ing, method):
    return {"name": name, "kcal": kcal, "p": p, "c": c, "f": f, "ing": ing, "method": method}


EXTRA = {
    "meat": {
        "Winter": [R("Beef & Mushroom Stroganoff with Brown Rice", 580, 44, 60, 17,
            ["150 g lean beef strips", "120 g mushrooms, sliced", "1 onion, sliced", "150 g Greek yogurt", "60 g dry brown rice", "1 tsp paprika"],
            "Cook the rice according to the packet. Brown the beef in a hot pan and set it aside. Soften the onion and mushrooms in the same pan for 6 min. Return the beef, stir in the yogurt off the heat and season with paprika. Serve over the rice.")],
        "Spring": [R("Lemon Herb Chicken with Peas", 500, 46, 40, 14,
            ["170 g chicken breast", "120 g peas, frozen", "100 g new potatoes", "1 lemon, zest and juice", "Fresh mint or parsley", "1 tsp olive oil"],
            "Boil the potatoes for 12 min. Rub the chicken with lemon zest, olive oil and herbs. Pan-fry for 5–6 min each side until cooked through. Add the peas to the potatoes for the last 2 min, drain and toss with lemon juice. Serve with the chicken.")],
        "Summer": [R("Chicken Souvlaki Skewers with Salad", 520, 45, 36, 19,
            ["170 g chicken thigh, boneless", "1 red pepper", "1 red onion", "Cucumber and tomato salad", "1 tbsp olive oil", "1 tsp oregano"],
            "Cut the chicken and vegetables into chunks. Thread onto skewers with the oil and oregano. Grill for 10–12 min, turning often, until the chicken is cooked through. Serve with the cucumber and tomato salad.")],
        "Autumn": [R("Pork Tenderloin with Roasted Apples", 530, 42, 42, 18,
            ["160 g pork tenderloin", "1 apple, cored and sliced", "150 g butternut squash", "1 tsp thyme", "1 tsp Dijon mustard", "1 tsp olive oil"],
            "Heat the oven to 200 °C. Roast the squash and apple with oil and thyme for 20 min. Spread mustard over the pork and roast it alongside for 18–20 min until its centre reaches 63 °C. Rest for 5 min, slice and serve with the roasted fruit.")],
    },
    "vegetarian": {
        "Winter": [R("Cheesy Potato & Lentil Bake", 520, 28, 62, 18,
            ["200 g potatoes, thinly sliced", "100 g green lentils, cooked", "60 g mature cheddar, grated", "150 g passata", "1 onion", "1 tsp mixed herbs"],
            "Heat the oven to 190 °C. Soften the onion, then stir in the lentils, passata and herbs. Layer the lentil mix and the potato slices in a dish. Top with cheese and bake for 35–40 min until the potatoes are soft and the top is golden.")],
        "Spring": [R("Courgette & Feta Frittata", 430, 30, 14, 26,
            ["6 eggs", "150 g courgette, grated", "60 g feta", "1 small onion", "1 tbsp olive oil", "Black pepper"],
            "Soften the onion in the oil in an ovenproof pan. Add the asparagus for 2 min. Beat the eggs with pepper and pour over. Crumble on the feta, cook on the hob for 3 min, then finish under the grill for 3–4 min until set.")],
        "Summer": [R("Caprese Quinoa Salad", 490, 28, 52, 20,
            ["80 g dry quinoa", "125 g mozzarella, drained", "200 g cherry tomatoes", "1 tbsp pesto", "Fresh basil", "1 tbsp olive oil"],
            "Rinse and cook the quinoa for 12 min, then cool. Halve the tomatoes and tear the mozzarella. Mix the quinoa with the pesto and oil, then fold in the tomatoes and cheese. Finish with basil and serve.")],
        "Autumn": [R("Pumpkin & Chickpea Coconut Curry", 510, 22, 62, 18,
            ["200 g pumpkin, cubed", "160 g chickpeas, drained", "150 ml light coconut milk", "1 tbsp curry paste", "60 g dry basmati rice", "Spinach"],
            "Cook the rice. Fry the curry paste for 1 min, then add the pumpkin and coconut milk. Simmer for 15 min until the pumpkin is soft. Add the chickpeas and spinach for the last 4 min, and serve with the rice.")],
    },
    "vegan": {
        "Winter": [R("Smoky Black Bean Chilli", 500, 26, 74, 10,
            ["160 g black beans, cooked", "120 g kidney beans, drained", "200 g chopped tomatoes", "1 onion", "1 tsp smoked paprika", "60 g dry brown rice"],
            "Cook the rice. Soften the onion, then add the paprika for 1 min. Stir in the beans and tomatoes and simmer for 20 min until thick. Serve with the rice.")],
        "Spring": [R("Pea & Mint Quinoa Bowl", 480, 24, 66, 12,
            ["80 g dry quinoa", "150 g peas, frozen", "150 g edamame", "Fresh mint", "Lemon juice", "1 tbsp olive oil"],
            "Cook the quinoa for 12 min and drain. Blanch the peas and edamame for 3 min. Toss everything with lemon juice, oil and chopped mint. Serve warm or cold.")],
        "Summer": [R("Chickpea Tabbouleh with Tofu Bites", 510, 32, 58, 16,
            ["150 g chickpeas, drained", "170 g firm tofu", "60 g bulgur wheat", "Cucumber and tomato", "Parsley and mint", "1 tbsp olive oil"],
            "Cover the bulgur with boiling water and leave for 10 min. Cube the tofu and fry in oil until golden. Chop the vegetables and herbs and combine with the bulgur, chickpeas and a little oil. Top with the tofu bites.")],
        "Autumn": [R("Roasted Squash & Lentil Soup", 460, 22, 70, 9,
            ["200 g butternut squash", "100 g red lentils", "1 onion", "1 litre vegetable stock", "1 tsp cumin", "1 slice wholemeal bread"],
            "Roast the squash at 200 °C for 25 min. Soften the onion and cumin, then add the lentils and stock. Simmer for 15 min, add the squash and blend until smooth. Serve with the bread.")],
    },
}
