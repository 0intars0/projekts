import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from openai import OpenAI
import sys

# ================= API KEY ===================
API_KEY = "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"
if "IEKOPĒ" in API_KEY or not API_KEY.strip().startswith("sk-"):
    temp = tk.Tk()
    temp.withdraw()
    messagebox.showerror(
        "API key nav ievadīts",
        "Lūdzu ievieto savu OpenAI API key kodā.\nBez tā lietotne nedarbosies."
    )
    temp.destroy()
    sys.exit()

client = OpenAI(api_key=API_KEY)
context = ""

# ================== THEME ===================
LIGHT = {
    "bg": "#f5f7fa",
    "fg": "#111",
    "box": "#ffffff",
    "btn": "#2563eb",
    "btn_hover": "#1e40af",
    "btn_text": "#ffffff",
    "radio_select": "#e0e7ff"
}

DARK = {
    "bg": "#0f172a",
    "fg": "#e5e7eb",
    "box": "#020617",
    "btn": "#3b82f6",
    "btn_hover": "#60a5fa",
    "btn_text": "#ffffff",
    "radio_select": "#1e293b"
}

theme = LIGHT

# ================== GUI ======================
root = tk.Tk()
root.title("AI matemātikas tutors")

sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
w, h = int(sw*0.75), int(sh*0.75)
x, y = (sw-w)//2, (sh-h)//2
root.geometry(f"{w}x{h}+{x}+{y}")

style = ttk.Style()
style.theme_use("default")
style.configure("TLabel", font=("Segoe UI", 11))
style.configure("TButton", font=("Segoe UI", 11, "bold"))
style.configure("TRadiobutton", font=("Segoe UI", 11))
style.configure("TFrame", background=theme["bg"])
style.configure("TCombobox", font=("Segoe UI", 11))

# ================== FUNCTIONS ===================
def apply_theme():
    colors = theme
    root.configure(bg=colors["bg"])
    style.configure("TFrame", background=colors["bg"])
    style.configure("TLabel", background=colors["bg"], foreground=colors["fg"])
    style.configure("TRadiobutton", background=colors["bg"], foreground=colors["fg"])
    style.configure("TButton", background=colors["btn"], foreground=colors["btn_text"])
    style.configure("TCombobox",
                    foreground=colors["fg"],
                    fieldbackground=colors["box"],
                    background=colors["box"])
    style.map("TCombobox",
              fieldbackground=[('readonly', colors["box"])],
              background=[('readonly', colors["box"])],
              foreground=[('readonly', colors["fg"])])
    input_text.configure(bg=colors["box"], fg=colors["fg"], insertbackground=colors["fg"])
    output_text.configure(bg=colors["box"], fg=colors["fg"], insertbackground=colors["fg"])
    input_answer.configure(bg=colors["box"], fg=colors["fg"], insertbackground=colors["fg"])

def toggle_theme():
    global theme
    theme = DARK if theme == LIGHT else LIGHT
    apply_theme()
    theme_button.config(text="🌞" if theme == DARK else "🌙")

def is_math(text):
    keywords = [
        # Integrāļi
        "integrāl", "integr", "∫", "atvasināj", "robež", "dx", "dy", "dz",
        "diferenciālvienādoj", "funkc", "deriv", "atvasināt", "antideriv",
        "sakārtot", "robežintegr", "definēts integrālis", "nepārtraukts funkc",
        "sakņu funkc", "polinoms", "logaritm", "trigonometr", "eksponenciāl", 
        "sin", "cos", "tan", "cot", "sec", "csc",

        # Matricas
        "matric", "determinant", "vektors", "rinda", "kolonn", "transponēt", 
        "invers", "skalārs", "eigen", "eigenvektors", "eigenvērtība", "rang", 
        "identitātes matric", "nulles matric", "simetrisk", "ortogonāl", 
        "singulār", "svd", "matricu reizinājums", "lineār", "transformāc", 
        "projekcij", "rotāc"
    ]
    return any(k in text.lower() for k in keywords)

def detect_topic_mismatch(text, selected_topic):
    text = text.lower()
    integral_keywords = [
        "integr", "∫", "dx", "dy", "dz", "atvasināj", "antideriv", "robežintegr",
        "definēts integrālis", "nepārtraukts funkc", "polinoms", "logaritm", 
        "trigonometr", "eksponenciāl", "sin", "cos", "tan", "cot", "sec", "csc"
    ]
    matrix_keywords = [
        "matric", "determinant", "vektors", "rinda", "kolonn", "transponēt", 
        "invers", "skalārs", "eigen", "eigenvektors", "eigenvērtība", "rang", 
        "identitātes matric", "nulles matric", "simetrisk", "ortogonāl", 
        "singulār", "svd", "matricu reizinājums", "lineār", "transformāc", 
        "projekcij", "rotāc"
    ]

    has_integral = any(k in text for k in integral_keywords)
    has_matrix = any(k in text for k in matrix_keywords)

    if selected_topic == "Integrāļi" and has_matrix:
        return "Izvēlēta tēma ir Integrāļi, bet ievade izskatās pēc uzdevuma par matricām.\n\nVai turpināt?"
    if selected_topic == "Matricas" and has_integral:
        return "Izvēlēta tēma ir Matricas, bet ievade izskatās pēc uzdevuma par integrāļiem.\n\nVai turpināt?"
    return None

def ask_ai(text, follow=False):
    global context
    if not follow:
        mismatch_msg = detect_topic_mismatch(text, topic_var.get())
        if mismatch_msg:
            if not messagebox.askyesno("Tēmas brīdinājums", mismatch_msg):
                return "❌ Skaitīšana pārtraukta, ievade neatbilst izvēlētajai tēmai."

    if not follow and not is_math(text):
        return "❌ Šī lietotne ir paredzēta tikai matemātikai."
    
    prompt = f"""
Tu esi augstākās matemātikas pasniedzējs.
Režīms: {mode_var.get()}
Nedod gala atbildi uzreiz.
Māci soli pa solim.

Iepriekš:
{context}

Tēma: {topic_var.get()}

Studenta ievade ({entry_type_var.get()}):
{text}
"""
    try:
        r = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        reply = r.choices[0].message.content
        context += "\n" + reply
        return reply
    except Exception as e:
        return f"❌ AI kļūda: {str(e)}"

def start_learning():
    global context
    context = ""
    user_text = input_text.get("1.0", tk.END).strip()
    if not user_text:
        messagebox.showwarning("Brīdinājums", "Ievadi teoriju, uzdevumu vai jautājumu.")
        return
    res = ask_ai(user_text)
    output_text.delete("1.0", tk.END)
    output_text.insert(tk.END, res)
    next_button.pack(side="left", padx=5)
    clear_button.pack(side="left", padx=5)

def next_step():
    res = ask_ai("", follow=True)
    output_text.insert(tk.END, "\n\n--- NĀKAMAIS SOLIS ---\n" + res)
    output_text.see(tk.END)

def clear_all():
    global context
    context = ""
    input_text.delete("1.0", tk.END)
    output_text.delete("1.0", tk.END)
    next_button.pack_forget()
    clear_button.pack_forget()

# ====== Lietotāja atbilde un keyword poga ======
def show_keywords():
    keywords_text = """
Integrāļi: integrāl, ∫, dx, dy, dz, atvasināj, antideriv, robežintegr, definēts integrālis, nepārtraukts funkc, polinoms, logaritm, trigonometr, eksponenciāl, sin, cos, tan, cot, sec, csc
Matricas: matric, determinant, vektors, rinda, kolonn, transponēt, invers, skalārs, eigen, eigenvektors, eigenvērtība, rang, identitātes matric, nulles matric, simetrisk, ortogonāl, singulār, svd, matricu reizinājums, lineār, transformāc, projekcij, rotāc
"""
    messagebox.showinfo("Atslēgvārdi", keywords_text)

def submit_answer():
    user_answer = input_answer.get("1.0", tk.END).strip()
    if len(user_answer) < 2:
        messagebox.showwarning("Brīdinājums", "Ievadi saprotamu jautājumu vai atbildi!")
        return
    res = ask_ai(user_answer, follow=True)
    output_text.insert(tk.END, "\n\n--- LIETOTĀJA ATBILDE ---\n" + res)
    input_answer.delete("1.0", tk.END)
    output_text.see(tk.END)

# ================== LAYOUT ===================
frame = ttk.Frame(root)
frame.pack(fill="both", expand=True, padx=20, pady=20)

# --- Augšējā rinda: labais stūris, tumsā/gaišā un keyword pogas ---
top_frame = ttk.Frame(frame)
top_frame.pack(fill="x", pady=5)

# labajā pusē augšā
theme_button = ttk.Button(top_frame, text="🌙", width=3, command=toggle_theme)
theme_button.pack(side="right", padx=5)

show_keywords_btn = ttk.Button(top_frame, text="🔑", width=3, command=show_keywords)
show_keywords_btn.pack(side="right", padx=5)

# --- Tēma un skaidrojuma veids ---
ttk.Label(frame, text="Tēma:").pack(anchor="w", pady=(10,0))
topic_var = tk.StringVar(value="Integrāļi")
topic_cb = ttk.Combobox(frame, textvariable=topic_var,
                        values=["Integrāļi", "Matricas"], state="readonly",
                        width=20)
topic_cb.pack(anchor="w", pady=2)

ttk.Label(frame, text="Skaidrošanas režīms:").pack(anchor="w", pady=(5,0))
mode_var = tk.StringVar(value="Soli pa solim")
mode_cb = ttk.Combobox(frame, textvariable=mode_var,
                       values=["Vienkārši", "Soli pa solim", "Padziļināti"], state="readonly",
                       width=20)
mode_cb.pack(anchor="w", pady=2)

# --- Ievades tips ---
entry_type_var = tk.StringVar(value="Teorija")
et_frame = ttk.Frame(frame)
et_frame.pack(anchor="w", pady=5)
ttk.Label(et_frame, text="Ievades tips:").pack(side="left")
ttk.Radiobutton(et_frame, text="Teorija", variable=entry_type_var, value="Teorija").pack(side="left", padx=5)
ttk.Radiobutton(et_frame, text="Uzdevums", variable=entry_type_var, value="Uzdevums").pack(side="left", padx=5)
ttk.Radiobutton(et_frame, text="Jautājums", variable=entry_type_var, value="Jautājums").pack(side="left", padx=5)

# --- Ievades teksts ---
ttk.Label(frame, text="Ievadi tekstu:").pack(anchor="w", pady=(10,0))
input_text = scrolledtext.ScrolledText(frame, height=6, font=("Segoe UI", 11))
input_text.pack(fill="x", pady=5)
input_scroll = input_text.vbar

# --- Lietotāja atbilde ---
ttk.Label(frame, text="Ievadi savu atbildi/jautājumu:").pack(anchor="w", pady=(10,0))
input_answer = scrolledtext.ScrolledText(frame, height=3, font=("Segoe UI", 11))
input_answer.pack(fill="x", pady=5)
ttk.Button(frame, text="Iesniegt atbildi", command=submit_answer).pack(pady=(0,10))

# --- Pogas ---
btn_frame = ttk.Frame(frame)
btn_frame.pack(pady=10)
start_btn = ttk.Button(btn_frame, text="Sākt skaidrojumu", command=start_learning)
start_btn.pack(side="left", padx=5)
next_button = ttk.Button(btn_frame, text="Nākamais solis", command=next_step)
clear_button = ttk.Button(btn_frame, text="Notīrīt", command=clear_all)

# --- AI izvade ---
ttk.Label(frame, text="AI skaidrojums:").pack(anchor="w", pady=(10,0))
output_text = scrolledtext.ScrolledText(frame, height=12, font=("Segoe UI", 11))
output_text.pack(fill="both", expand=True, pady=5)
output_scroll = output_text.vbar

# --- Pielieto tēmu ---
apply_theme()
root.mainloop()
