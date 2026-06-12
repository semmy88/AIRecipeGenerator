import os
import streamlit as st
from dotenv import load_dotenv
import cohere
import json
from datetime import datetime

load_dotenv()

co = cohere.ClientV2(os.getenv("COHERE_API_KEY"))

HISTORY_FILE = "history.json"

def load_history():
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            history = json.load(file)

        for item in history:
            if "name" not in item:
                recipe_name = "Unknown Recipe"

                for line in item["recipe"].splitlines():
                    if "Recipe Name:" in line:
                        recipe_name = line.replace("Recipe Name:", "").strip()
                        break

                item["name"] = recipe_name

        return history

    except:
        return []
def save_recipe(recipe_text, ingredients):
    history = load_history()

    recipe_name = "Unknown Recipe"

    for line in recipe_text.splitlines():
        if "Recipe Name:" in line:
            recipe_name = line.replace("Recipe Name:", "").strip()
            break

    history.insert(0, {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "name": recipe_name,
        "ingredients": ingredients,
        "recipe": recipe_text
    })

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4)

def clear_history():
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump([], file)

st.set_page_config(
    page_title="AI Recipe Generator",
    layout="wide"
)

st.title("AI Recipe Generator")
st.write("Enter the ingredients you have at home and AI will generate one or two recipes for you.")

if "show_history" not in st.session_state:
    st.session_state.show_history = False

left, right = st.columns([1, 2])

with left:
    ingredients = st.text_area(
        "Ingredients",
        placeholder="e.g. biscuits, banana, cocoa, coconut, sugar, chicken, rice, peppers",
        height=160
    )

    diet = st.selectbox(
        "Recipe Type",
        ["Normal", "Vegetarian", "Healthy", "Quick", "High Protein"]
    )

    generate = st.button("Generate Recipe")

if st.button("Recipe History"):
    st.session_state.show_history = not st.session_state.show_history

clear_history_btn = st.button("Clear History")

st.info(
    "If you enter ingredients for both desserts and meals, AI will separate them into two recipes."
)

if clear_history_btn:
    clear_history()
    st.success("Recipe history cleared.")

with right:
    if not generate:
        st.subheader("Generated Recipe")
        st.write('The recipe will appear here after you click "Generate Recipe".')

        st.divider()
        st.write("▣ **Ingredients**")
        st.divider()
        st.write("♨ **Instructions**")
        st.divider()
        st.write("◷ **Preparation Time**")
        st.divider()
        st.write("▥ **Difficulty**")
        st.divider()
        st.write("♨ **Approximate Calories**")

    else:
        if ingredients.strip() == "":
            st.warning("Please enter some ingredients.")
        elif os.getenv("COHERE_API_KEY") is None:
            st.error("API key is missing. Check your .env file.")
        else:
            prompt = f"""
You are a professional chef.

Ingredients:
{ingredients}

Recipe Type:
{diet}

Instructions:
1. Use ONLY the ingredients provided by the user.
2. Do NOT add ingredients that are not listed.
3. If ingredients belong to different categories, such as dessert and savory meal, create up to 2 separate recipes.
4. Do not mix dessert ingredients with savory ingredients.
5. Generate realistic recipes that actually make sense.
6. Use common recipe names that exist in real life.
7. Use clear and natural English.
8. Include preparation time.
9. Include difficulty level.
10. Include approximate calories.
11. If no ingredients are left unused, write: "No unused ingredients."
12. If the user writes ingredient names with spelling mistakes, automatically correct them before generating the recipe.
13. For example, if the user writes "chiken", understand it as "chicken"; if they write "tomatos", understand it as "tomatoes".
14. In the recipe output, always write the corrected ingredient names correctly.
15. Correct common spelling mistakes in the final output, such as "bisquits" to "biscuits".
16. If the user provides quantities, use them exactly.
17. If the user does not provide quantities, estimate reasonable quantities for the ingredients that the user listed.
18. Do not add ingredients that were not provided by the user.
19. You may adjust the quantities of the provided ingredients to create a realistic recipe.
20. Prefer realistic measurements such as tbsp, tsp, grams, ml, cups, or pieces.
21. Do not create a second recipe if all ingredients can be used naturally in a single recipe.
22. Only create a second recipe when there are clearly enough ingredients for two separate dishes.
23. Even if the person didn't write the ingredients right you correct the English when presenting the recipe.

Format:

RECIPE 1

Recipe Name:

Ingredients:

Instructions:

Preparation Time:

Difficulty:

Approximate Calories:


RECIPE 2 (if needed)

Recipe Name: 

Ingredients:

Instructions:

Preparation Time:

Difficulty:

Approximate Calories:


Unused Ingredients:
"""

            with st.spinner("AI is generating your recipe..."):
                try:
                    response = co.chat(
                        model="command-a-03-2025",
                        messages=[
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        temperature=0.1
                    )

                    recipe = response.message.content[0].text 

                    save_recipe(recipe, ingredients)

                    if len(recipe) < 50 or "SUS" in recipe or "At." in recipe:
                        st.error("The model returned an invalid response. Please try again.")
                    else:
                        st.subheader("Generated Recipe")
                        st.write(recipe)

                except Exception as e:
                    st.error("An error occurred while generating the recipe.")
                    st.write(e)

if st.session_state.show_history:
    st.subheader("Recipe History")

    history = load_history()

    if len(history) == 0:
        st.info("No saved recipes yet.")
    else:
        for item in history:
            with st.expander(f"{item['date']} | {item.get('name', 'Unknown Recipe')}"):
                st.write(item["recipe"])
st.write("AI Recipe Generator 2026")