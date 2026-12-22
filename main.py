"""Launch DonateWise from this folder using Python IDLE or Python."""

from constants import DATA_FOLDER
from menus import choose, main_menu
from storage import load


def run():
    """Open the selected dataset and start the console controller."""
    try:
        while True:
            selected = choose("Open DonateWise", ("Open Database", "Exit"), None)
            if selected == 2:
                break
            try:
                records, store = load(DATA_FOLDER)
            except ValueError as error:
                print("Unable to open the dataset. " + str(error))
                continue
            main_menu(records, store)
            break
    except (EOFError, KeyboardInterrupt):
        print("\nSession ended.")
    print("Goodbye.")


run()
