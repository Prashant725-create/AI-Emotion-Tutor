import tkinter as tk
from tkinter import messagebox
import speech_recognition as sr

def show_prompt(message):
    """Shows a non-blocking prompt."""
    root = tk.Tk()
    root.withdraw() # Hide the main window
    response = messagebox.askyesno("AI Helper", message)
    root.destroy()
    return response

def show_solution(solution_text):
    """Displays the final solution in a pop-up."""
    root = tk.Tk()
    root.title("Solution")
    text_widget = tk.Text(root, wrap=tk.WORD, width=60, height=10)
    text_widget.pack(padx=10, pady=10)
    text_widget.insert(tk.END, solution_text)
    tk.Button(root, text="Close", command=root.destroy).pack(pady=5)
    root.mainloop()

def listen_for_yes():
    """Listens for a 'yes' command. Returns True if 'yes' is heard."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening for your confirmation ('yes')...")
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=3)
            text = r.recognize_google(audio).lower()
            print(f"You said: {text}")
            if "yes" in text:
                return True
        except sr.UnknownValueError:
            print("Could not understand audio")
        except sr.RequestError as e:
            print(f"Could not request results; {e}")
        except Exception as e:
            print(f"An error occurred: {e}")
    return False

# To test this file alone:
# if __name__ == "__main__":
#     if show_prompt("Do you want a solution?"):
#         print("User clicked Yes.")
#         # show_solution("Here is a sample solution to the problem you asked.")
#     if listen_for_yes():
#         print("User said yes.")