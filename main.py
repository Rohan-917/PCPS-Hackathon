"""Launch DonateWise from this folder using Python IDLE or Python."""

from constants import DATA_FOLDER, SAMPLE_FOLDER
from menus import choose, main_menu
from storage import load


def run():
    """Open the selected dataset and start the console controller."""
    try:
        while True:
            selected = choose("Open DonateWise", ("Open local records", "Practice with fictional records"), "Exit")
            if not selected:
                break
            try:
                practice = selected == 2
                folder = SAMPLE_FOLDER if practice else DATA_FOLDER
                records, store = load(folder, practice)
            except ValueError as error:
                print("Unable to open the dataset. " + str(error))
                continue
            if practice:
                print("Practice changes last for this session. Exports use a practice- prefix.")
            main_menu(records, store)
            break
    except (EOFError, KeyboardInterrupt):
        print("\nSession ended.")
    print("Goodbye.")


run()
