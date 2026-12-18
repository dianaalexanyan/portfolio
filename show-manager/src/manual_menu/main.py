from __future__ import annotations

from .classes import ShowManager


def read_int(prompt):
    while True:
        value = input(prompt).strip()
        if not value:
            print("Please enter a number.")
            continue
        try:
            return int(value)
        except ValueError:
            print("Invalid number, try again.")


def read_float(prompt):
    while True:
        value = input(prompt).strip()
        if not value:
            print("Please enter a number.")
            continue
        try:
            return float(value)
        except ValueError:
            print("Invalid number, try again.")


def ask_user_name():
    name = input("User name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return None
    return name


def ask_show_title():
    title = input("Show title: ").strip()
    if not title:
        print("Title cannot be empty.")
        return None
    return title


def view_watchlist(manager: ShowManager, user_name):
    titles = manager.raw_watchlist(user_name)
    if titles is None:
        return
    if not titles:
        print("Watchlist is empty.")
        return

    details = {show.title: show for show in manager.watchlist_details(user_name) or []}
    print(f"{user_name}'s watchlist:")
    for index, title in enumerate(titles, start=1):
        show = details.get(title)
        if show:
            print(f"{index}. {show.title} ({show.genre}, {show.duration} min, rating {show.rating})")
        else:
            print(f"{index}. {title} (not currently in the library)")


def main():
    manager = ShowManager()
    manager.load()
    print("Welcome to your Show Manager!")

    while True:
        print("\n1. Create user")
        print("2. Add show")
        print("3. Add show to a user's watchlist")
        print("4. View user's watchlist")
        print("5. Mark show as watched")
        print("6. Show recommendations")
        print("7. Show statistics")
        print("8. Save and exit")

        choice = input("Select an option: ").strip()

        if choice == "1":
            name = ask_user_name()
            if name:
                manager.create_user(name)

        elif choice == "2":
            title = ask_show_title()
            if not title:
                continue
            genre = input("Genre: ").strip()
            if not genre:
                print("Genre cannot be empty.")
                continue
            duration = read_int("Duration in minutes: ")
            rating = read_float("Library rating (0-10): ")
            manager.add_show(title, genre, duration, rating)

        elif choice == "3":
            name = ask_user_name()
            if not name:
                continue
            title = ask_show_title()
            if not title:
                continue
            manager.add_to_watchlist(name, title)

        elif choice == "4":
            name = ask_user_name()
            if not name:
                continue
            view_watchlist(manager, name)

        elif choice == "5":
            name = ask_user_name()
            if not name:
                continue
            title = ask_show_title()
            if not title:
                continue
            rating = read_float("Your rating (0-10): ")
            manager.mark_watched(name, title, rating)

        elif choice == "6":
            name = ask_user_name()
            if not name:
                continue
            picks = manager.recommendations(name)
            if picks is None:
                continue
            if not picks:
                print("No recommendations right now.")
            else:
                print("Recommendations:")
                for index, show in enumerate(picks, start=1):
                    print(f"{index}. {show.title} ({show.genre}, {show.duration} min, rating {show.rating})")

        elif choice == "7":
            name = ask_user_name()
            if not name:
                continue
            stats = manager.statistics(name)
            if stats is None:
                continue
            print(f"Total minutes watched: {stats['total_minutes']}")
            print(f"Shows watched: {stats['watched_count']}")
            if stats["genres"]:
                print("Genre distribution:")
                for genre, count in stats["genres"].items():
                    print(f"  {genre}: {count}")
            else:
                print("No genre data yet.")

        elif choice == "8":
            manager.save()
            print("Goodbye!")
            break

        else:
            print("Please choose a number from 1 to 8.")


if __name__ == "__main__":
    main()
