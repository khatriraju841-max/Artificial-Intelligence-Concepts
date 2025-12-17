from tkinter import *
import random
from owlready2 import *

# ------------------- LOAD ONTOLOGY -------------------
onto = get_ontology("chemistry.owl").load()

# ------------------- MAIN WINDOW -------------------
root = Tk()
root.title("ChemITS – Atomic & Molecular Chemistry Tutor")
root.geometry("800x750")
root.config(bg="#fdf6e3")  # Soft pastel background

# ------------------- GLOBAL VARIABLES -------------------
score = {"correct": 0, "total": 0}
current_answer = None
current_entity = None
current_topic = None
hint_stage = 0
values = {}

# ------------------- FEEDBACK, TIPS & FUN FACTS -------------------
CORRECT_FEEDBACK = ["Awesome! ✅", "Great job! 🌟", "You nailed it! 👍"]
INCORRECT_FEEDBACK = ["Not quite, try again! 🤔", "Almost! Check your answer. 🔍"]
FUN_FACTS = [
    "Hydrogen is the most abundant element in the universe!",
    "Oxygen makes up ~21% of Earth's atmosphere.",
    "Carbon dioxide is a greenhouse gas but essential for photosynthesis!",
    "Atoms combine to form molecules which determine chemical properties.",
    "Chemical reactions transform substances into new ones, releasing or absorbing energy."
]

# ------------------- FRAME MANAGEMENT -------------------
frames = {}

def show_frame(frame_name):
    global current_topic
    current_topic = frame_name
    frame = frames[frame_name]
    frame.tkraise()
    ask_question(frame_name)

# ------------------- CREATE FRAMES -------------------
topics_list = ["Atom", "Molecule", "Reaction"]

for topic in topics_list:
    frame = Frame(root, bg="#c7ecee")  # pastel cyan
    frame.place(relwidth=1, relheight=1)
    frames[topic] = frame

    # Title
    Label(frame, text=f"{topic} Tutor", font=("Arial", 22, "bold"),
          bg="#c7ecee", fg="#786fa6").pack(pady=20)

    # Score
    score_label = Label(frame, text=f"Score: {score['correct']}/{score['total']}",
                        font=("Arial", 16, "bold"), bg="#c7ecee", fg="#30336b")
    score_label.pack(pady=10)
    frames[topic+"_score_label"] = score_label

    # Question label
    q_label = Label(frame, text="", font=("Consolas", 16), bg="#c7ecee", justify=LEFT, wraplength=750)
    q_label.pack(pady=15)
    frames[topic+"_question_label"] = q_label

    # Entry
    entry = Entry(frame, font=("Arial", 18), width=15)
    entry.pack(pady=10)
    frames[topic+"_entry"] = entry

    # Feedback
    feedback = Label(frame, text="", font=("Arial", 15, "bold"), bg="#c7ecee")
    feedback.pack(pady=10)
    frames[topic+"_feedback"] = feedback

    # Hint
    hint = Label(frame, text="", font=("Arial", 14), bg="#c7ecee", fg="#30336b", justify=LEFT, wraplength=700)
    hint.pack(pady=10)
    frames[topic+"_hint"] = hint

    # Buttons Frame
    btn_frame = Frame(frame, bg="#c7ecee")
    btn_frame.pack(pady=10)

    check_btn = Button(btn_frame, text="Check Answer", font=("Arial", 16, "bold"),
                       bg="#f8a5c2", fg="white", command=lambda t=topic: check_answer(t))
    check_btn.grid(row=0, column=0, padx=10)

    next_btn = Button(btn_frame, text="Next Question", font=("Arial", 16, "bold"),
                      bg="#f6e58d", fg="black", command=lambda t=topic: ask_question(t))
    next_btn.grid(row=0, column=1, padx=10)
    next_btn.grid_remove()
    frames[topic+"_next_btn"] = next_btn

    # Hint button
    Button(frame, text="Hint", font=("Arial", 16, "bold"), bg="#82ccdd", fg="white",
           command=lambda t=topic: give_hint(t)).pack(pady=5)

    # Back to Menu
    Button(frame, text="Back to Menu", font=("Arial", 14, "bold"), bg="#ffb347", fg="white",
           command=lambda: show_main_menu()).pack(pady=5)

# ------------------- MAIN MENU -------------------
main_menu = Frame(root, bg="#fdf6e3")
main_menu.place(relwidth=1, relheight=1)

Label(main_menu, text="ChemITS – Atomic & Molecular Chemistry", font=("Arial", 23, "bold"),
      bg="#fdf6e3", fg="#786fa6").pack(pady=20)

description_text = (
    "Welcome to the Intelligent Tutoring System for Atomic & Molecular Chemistry!\n\n"
    "• Practice identifying properties of atoms, molecules, and chemical reactions.\n"
    "• Hints are available to guide you step-by-step.\n"
    "• Your score is tracked to monitor your progress.\n\n"
    "Click a topic below to start learning!"
)
Label(main_menu, text=description_text, font=("Arial", 14), bg="#fdf6e3", fg="#30336b", justify=LEFT, wraplength=700).pack(pady=10)

tip_label = Label(main_menu, font=("Arial", 14, "italic"), bg="#fdf6e3", fg="#786fa6", justify=LEFT, wraplength=700)
tip_label.pack(pady=5)

# Buttons for topics
for t in topics_list:
    Button(main_menu, text=t, font=("Arial", 14, "bold"), bg="#f8a5c2", fg="white", width=20,
           command=lambda t=t: show_frame(t)).pack(pady=5)

# ------------------- DYNAMIC TIP -------------------
def update_tip():
    tip_text = random.choice(FUN_FACTS)
    tip_label.config(text=f"💡 {tip_text}")
    main_menu.after(5000, update_tip)

def show_main_menu():
    update_tip()
    main_menu.tkraise()

# ------------------- QUESTION GENERATOR -------------------
reaction_examples = [
    {"equation": "2H2 + O2 → 2H2O", "type": "Synthesis"},
    {"equation": "2KClO3 → 2KCl + 3O2", "type": "Decomposition"},
    {"equation": "NaOH + HCl → NaCl + H2O", "type": "Neutralization"},
    {"equation": "CH4 + 2O2 → CO2 + 2H2O", "type": "Combustion"}
]

def ask_question(topic):
    global current_answer, current_entity, hint_stage
    hint_stage = 0
    frames[topic+"_hint"].config(text="")
    frames[topic+"_feedback"].config(text="")
    frames[topic+"_entry"].delete(0, END)
    frames[topic+"_next_btn"].grid_remove()

    if topic == "Atom":
        atom = random.choice(list(onto.Atom.instances()))
        current_entity = atom
        current_answer = len(atom.hasProton)
        frames[topic+"_question_label"].config(
            text=f"Atom: {atom.hasName}\nSymbol: {atom.hasSymbol}\n\nEnter number of protons:"
        )

    elif topic == "Molecule":
        question_type = random.choice(["ontology", "random"])
        if question_type == "ontology":
            molecule = random.choice(list(onto.Molecule.instances()))
            current_entity = molecule
            current_answer = molecule.atomCount[0] if molecule.atomCount else len(molecule.isPartOf)
            atom_names = [a.hasName[0] for a in molecule.isPartOf if hasattr(a, "hasName")]
            frames[topic+"_question_label"].config(
                text=f"Molecule: {molecule.hasName[0] if molecule.hasName else molecule.name}\n"
                     f"Composed of: {', '.join(atom_names)}\n\nEnter number of atoms in molecule:"
            )
        else:
            atoms = ["H", "C", "O", "N"]
            counts = {atom: random.randint(1, 3) for atom in atoms}
            current_entity = counts
            current_answer = sum(counts.values())
            formula = "".join(f"{atom}{counts[atom] if counts[atom]>1 else ''}" for atom in atoms if counts[atom]>0)
            frames[topic+"_question_label"].config(
                text=f"Random Molecule: {formula}\nEnter total number of atoms in molecule:"
            )

    elif topic == "Reaction":
        reaction = random.choice(reaction_examples)
        current_entity = reaction
        question_type = random.choice(["total_atoms", "reaction_type"])
        if question_type == "total_atoms":
            # Count total atoms in the reaction equation (ignoring coefficients for simplicity)
            total_atoms = sum(int(char) for char in ''.join(filter(lambda x: x.isdigit() or x.isalpha(), reaction["equation"])) if char.isdigit())
            current_answer = total_atoms
            frames[topic+"_question_label"].config(
                text=f"Reaction: {reaction['equation']}\n\nEnter total number of atoms in the reaction:"
            )
        else:
            current_answer = reaction["type"]
            frames[topic+"_question_label"].config(
                text=f"Reaction: {reaction['equation']}\n\nIdentify the type of reaction:\n"
                     f"1 → Synthesis\n"
                     f"2 → Decomposition\n"
                     f"3 → Combustion\n"
                     f"4 → Neutralization\n\nEnter the number corresponding to the reaction type:"
            )


# ------------------- HINT SYSTEM -------------------
def give_hint(topic):
    global hint_stage
    if hint_stage == 0:
        frames[topic+"_hint"].config(text=f"Hint 1: Think about the definition and properties of {topic.lower()}.")
    elif hint_stage == 1:
        if topic == "Atom":
            frames[topic+"_hint"].config(text=f"Hint 2: Check the number of protons in {current_entity.hasName}.")
        elif topic == "Molecule":
            if isinstance(current_entity, dict):
                frames[topic+"_hint"].config(text=f"Hint 2: Count each atom in the formula: {current_entity}")
            else:
                atom_list = [a.hasName[0] for a in current_entity.isPartOf if hasattr(a, "hasName")]
                frames[topic+"_hint"].config(text=f"Hint 2: Count the atoms: {', '.join(atom_list)}")
        elif topic == "Reaction":
            if isinstance(current_entity, dict):
                frames[topic+"_hint"].config(text=f"Hint 2: Sum all atoms carefully in reactants and products.")
            else:
                frames[topic+"_hint"].config(text=f"Hint 2: Consider the type or count of atoms in the reaction.")
    else:
        frames[topic+"_hint"].config(text="No more hints available.")
    hint_stage += 1

# ------------------- CHECK ANSWER -------------------
def check_answer(topic):
    global score
    try:
        user_value = frames[topic+"_entry"].get().strip()
        score['total'] += 1
        if topic == "Reaction" and isinstance(current_answer, str):
            correct = user_value.lower() == current_answer.lower()
        else:
            correct = int(user_value) == current_answer

        if correct:
            score['correct'] += 1
            frames[topic+"_feedback"].config(text=random.choice(CORRECT_FEEDBACK), fg="#2e7d32")
        else:
            frames[topic+"_feedback"].config(text=f"❌ Incorrect.\nCorrect Answer = {current_answer}", fg="#c62828")

        frames[topic+"_score_label"].config(text=f"Score: {score['correct']}/{score['total']}")
        frames[topic+"_next_btn"].grid()
    except:
        frames[topic+"_feedback"].config(text="Enter a valid answer!", fg="#c62828")

# ------------------- START APP -------------------
update_tip()
show_main_menu()
root.mainloop()
