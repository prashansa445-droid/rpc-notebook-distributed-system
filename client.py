import xmlrpc.client
from datetime import datetime

SERVER_URL = "http://localhost:8000"


def connect_to_server():
    try:
        proxy = xmlrpc.client.ServerProxy(SERVER_URL, allow_none=True)
        response = proxy.ping()
        print(f"Connected to server: {response}")
        return proxy
    except Exception as e:
        print(f"Could not connect to server: {e}")
        return None


def add_note_ui(proxy):
    try:
        topic = input("Enter topic: ").strip()
        text = input("Enter note text: ").strip()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        result = proxy.add_note(topic, text, timestamp)
        print(result["message"])
    except Exception as e:
        print(f"Error while adding note: {e}")


def get_notes_ui(proxy):
    try:
        topic = input("Enter topic to read: ").strip()
        result = proxy.get_notes(topic)

        print(result["message"])
        if result["success"]:
            notes = result["notes"]
            if not notes:
                print("No notes found.")
            else:
                for i, note in enumerate(notes, start=1):
                    print(f"\nNote {i}")
                    print(f"Timestamp: {note['timestamp']}")
                    print(f"Text: {note['text']}")
    except Exception as e:
        print(f"Error while reading notes: {e}")


def list_topics_ui(proxy):
    try:
        result = proxy.get_all_topics()
        if result["success"]:
            topics = result["topics"]
            if topics:
                print("\nAvailable topics:")
                for i, topic in enumerate(topics, start=1):
                    print(f"{i}. {topic}")
            else:
                print("No topics found.")
        else:
            print(result.get("message", "Failed to get topics."))
    except Exception as e:
        print(f"Error while listing topics: {e}")


def search_wikipedia_ui(proxy):
    try:
        search_term = input("Enter search term for Wikipedia: ").strip()
        result = proxy.search_wikipedia(search_term)

        if result["success"]:
            print("\nWikipedia result:")
            print(f"Search term: {result['search_term']}")
            print(f"Title: {result['title']}")
            print(f"Description: {result['description']}")
            print(f"Link: {result['link']}")
        else:
            print(result["message"])
    except Exception as e:
        print(f"Error while searching Wikipedia: {e}")


def append_wikipedia_ui(proxy):
    try:
        topic = input("Enter topic to append Wikipedia info to: ").strip()
        search_term = input("Enter Wikipedia search term: ").strip()

        result = proxy.append_wikipedia_to_topic(topic, search_term)
        print(result["message"])
    except Exception as e:
        print(f"Error while appending Wikipedia data: {e}")


def main():
    proxy = connect_to_server()
    if proxy is None:
        return

    while True:
        print("\n--- RPC Notebook Client ---")
        print("1. Add note")
        print("2. Get notes by topic")
        print("3. List all topics")
        print("4. Search Wikipedia")
        print("5. Append Wikipedia result to topic")
        print("6. Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_note_ui(proxy)
        elif choice == "2":
            get_notes_ui(proxy)
        elif choice == "3":
            list_topics_ui(proxy)
        elif choice == "4":
            search_wikipedia_ui(proxy)
        elif choice == "5":
            append_wikipedia_ui(proxy)
        elif choice == "6":
            print("Exiting client...")
            break
        else:
            print("Invalid option. Please choose again.")


if __name__ == "__main__":
    main()