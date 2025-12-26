import json
import os
import csv
from datetime import datetime
from collections import defaultdict


class Contact:
    def __init__(self, name, phone, email, address="", group="General",
                 birthday="", notes="", is_favorite=False):
        self.name = name
        self.phone = phone
        self.email = email
        self.address = address
        self.group = group
        self.birthday = birthday
        self.notes = notes
        self.is_favorite = is_favorite
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.last_updated = self.created_at

    def to_dict(self):
        return {
            'name': self.name,
            'phone': self.phone,
            'email': self.email,
            'address': self.address,
            'group': self.group,
            'birthday': self.birthday,
            'notes': self.notes,
            'is_favorite': self.is_favorite,
            'created_at': self.created_at,
            'last_updated': self.last_updated
        }

    def display(self):
        print(f"\n{'=' * 40}")
        print(f"Name: {self.name}")
        print(f"Phone: {self.phone}")
        print(f"Email: {self.email}")
        if self.address:
            print(f"Address: {self.address}")
        if self.birthday:
            print(f"Birthday: {self.birthday}")
        print(f"Group: {self.group}")
        if self.notes:
            print(f"Notes: {self.notes}")
        print(f"Favorite: {'★' if self.is_favorite else '☆'}")
        print(f"Last Updated: {self.last_updated}")
        print(f"{'=' * 40}")


class ContactBook:
    def __init__(self, filename="contacts.json"):
        self.filename = filename
        self.contacts = []
        self.groups = ["Family", "Friends", "Work", "General"]
        self.load_contacts()

    def load_contacts(self):
        """Load contacts from JSON file"""
        try:
            if os.path.exists(self.filename):
                with open(self.filename, 'r') as file:
                    data = json.load(file)
                    self.contacts = [Contact(**contact) for contact in data]
                print(f"Loaded {len(self.contacts)} contacts.")
            else:
                self.contacts = []
                print("No existing contacts found. Starting fresh.")
        except Exception as e:
            print(f"Error loading contacts: {e}")
            self.contacts = []

    def save_contacts(self):
        """Save contacts to JSON file"""
        try:
            with open(self.filename, 'w') as file:
                json.dump([contact.to_dict() for contact in self.contacts],
                          file, indent=2)
            print("Contacts saved successfully!")
        except Exception as e:
            print(f"Error saving contacts: {e}")

    def add_contact(self):
        """Add a new contact"""
        print("\n" + "=" * 40)
        print("ADD NEW CONTACT")
        print("=" * 40)

        name = input("Enter name: ").strip()
        if not name:
            print("Name cannot be empty!")
            return

        # Check for duplicate
        if any(contact.name.lower() == name.lower() for contact in self.contacts):
            print(f"Contact '{name}' already exists!")
            return

        phone = input("Enter phone number: ").strip()
        email = input("Enter email: ").strip()
        address = input("Enter address (optional): ").strip()

        # Group selection
        print("\nAvailable groups:")
        for i, group in enumerate(self.groups, 1):
            print(f"{i}. {group}")
        group_choice = input(f"Select group (1-{len(self.groups)}), default 4: ").strip()
        group = self.groups[int(group_choice) - 1] if group_choice.isdigit() and 1 <= int(group_choice) <= len(
            self.groups) else "General"

        birthday = input("Enter birthday (YYYY-MM-DD, optional): ").strip()
        notes = input("Enter notes (optional): ").strip()

        favorite = input("Mark as favorite? (y/n): ").strip().lower() == 'y'

        contact = Contact(name, phone, email, address, group, birthday, notes, favorite)
        self.contacts.append(contact)
        self.save_contacts()
        print(f"\nContact '{name}' added successfully!")

    def view_all_contacts(self, sort_by='name'):
        """Display all contacts with sorting options"""
        if not self.contacts:
            print("No contacts found!")
            return

        print("\n" + "=" * 60)
        print(f"ALL CONTACTS (Sorted by {sort_by})")
        print("=" * 60)

        # Sorting
        if sort_by == 'name':
            sorted_contacts = sorted(self.contacts, key=lambda x: x.name.lower())
        elif sort_by == 'group':
            sorted_contacts = sorted(self.contacts, key=lambda x: (x.group, x.name.lower()))
        elif sort_by == 'favorite':
            sorted_contacts = sorted(self.contacts, key=lambda x: (not x.is_favorite, x.name.lower()))
        else:
            sorted_contacts = self.contacts

        # Display
        print(f"{'No.':<4} {'Name':<20} {'Phone':<15} {'Email':<25} {'Group':<10} {'Favorite':<8}")
        print("-" * 60)

        for i, contact in enumerate(sorted_contacts, 1):
            favorite_star = '★' if contact.is_favorite else ''
            print(f"{i:<4} {contact.name:<20} {contact.phone:<15} {contact.email[:25]:<25} "
                  f"{contact.group:<10} {favorite_star:<8}")

        # Show statistics
        total = len(self.contacts)
        favorites = sum(1 for c in self.contacts if c.is_favorite)
        print(f"\nTotal: {total} contacts | Favorites: {favorites}")

    def search_contacts(self):
        """Search contacts by various criteria"""
        print("\n" + "=" * 40)
        print("SEARCH CONTACTS")
        print("=" * 40)
        print("1. By Name")
        print("2. By Phone")
        print("3. By Email")
        print("4. By Group")
        print("5. By Keyword (Search all fields)")
        choice = input("Select search type (1-5): ").strip()

        search_term = input("Enter search term: ").strip().lower()
        results = []

        if choice == '1':
            results = [c for c in self.contacts if search_term in c.name.lower()]
        elif choice == '2':
            results = [c for c in self.contacts if search_term in c.phone]
        elif choice == '3':
            results = [c for c in self.contacts if search_term in c.email.lower()]
        elif choice == '4':
            results = [c for c in self.contacts if search_term in c.group.lower()]
        elif choice == '5':
            results = [
                c for c in self.contacts
                if (search_term in c.name.lower() or
                    search_term in c.phone or
                    search_term in c.email.lower() or
                    search_term in c.address.lower() or
                    search_term in c.notes.lower())
            ]

        if results:
            print(f"\nFound {len(results)} contact(s):")
            for contact in results:
                contact.display()
        else:
            print("No contacts found matching your search.")

    def update_contact(self):
        """Update an existing contact"""
        if not self.contacts:
            print("No contacts to update!")
            return

        self.view_all_contacts()
        try:
            index = int(input("\nEnter contact number to update: ")) - 1
            if 0 <= index < len(self.contacts):
                contact = self.contacts[index]
                contact.display()

                print("\nWhat would you like to update?")
                print("1. Name")
                print("2. Phone")
                print("3. Email")
                print("4. Address")
                print("5. Group")
                print("6. Birthday")
                print("7. Notes")
                print("8. Toggle Favorite")
                print("9. Cancel")

                field_choice = input("Select field (1-9): ").strip()

                if field_choice == '1':
                    contact.name = input(f"New name [{contact.name}]: ").strip() or contact.name
                elif field_choice == '2':
                    contact.phone = input(f"New phone [{contact.phone}]: ").strip() or contact.phone
                elif field_choice == '3':
                    contact.email = input(f"New email [{contact.email}]: ").strip() or contact.email
                elif field_choice == '4':
                    contact.address = input(f"New address [{contact.address}]: ").strip() or contact.address
                elif field_choice == '5':
                    print("\nAvailable groups:")
                    for i, g in enumerate(self.groups, 1):
                        print(f"{i}. {g}")
                    group_choice = input(f"Select group (1-{len(self.groups)}) [{contact.group}]: ").strip()
                    if group_choice.isdigit() and 1 <= int(group_choice) <= len(self.groups):
                        contact.group = self.groups[int(group_choice) - 1]
                elif field_choice == '6':
                    contact.birthday = input(f"New birthday [{contact.birthday}]: ").strip() or contact.birthday
                elif field_choice == '7':
                    contact.notes = input(f"New notes [{contact.notes}]: ").strip() or contact.notes
                elif field_choice == '8':
                    contact.is_favorite = not contact.is_favorite
                    print(f"Favorite status changed to: {'★' if contact.is_favorite else '☆'}")
                elif field_choice == '9':
                    print("Update cancelled.")
                    return

                contact.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")
                self.save_contacts()
                print("\nContact updated successfully!")
                contact.display()
            else:
                print("Invalid contact number!")
        except ValueError:
            print("Please enter a valid number!")

    def delete_contact(self):
        """Delete a contact"""
        if not self.contacts:
            print("No contacts to delete!")
            return

        self.view_all_contacts()
        try:
            index = int(input("\nEnter contact number to delete: ")) - 1
            if 0 <= index < len(self.contacts):
                contact = self.contacts[index]
                contact.display()

                confirm = input(f"\nAre you sure you want to delete '{contact.name}'? (y/n): ").strip().lower()
                if confirm == 'y':
                    deleted_name = self.contacts.pop(index).name
                    self.save_contacts()
                    print(f"Contact '{deleted_name}' deleted successfully!")
                else:
                    print("Deletion cancelled.")
            else:
                print("Invalid contact number!")
        except ValueError:
            print("Please enter a valid number!")

    def view_statistics(self):
        """Display contact statistics"""
        if not self.contacts:
            print("No contacts to show statistics for!")
            return

        print("\n" + "=" * 40)
        print("CONTACT STATISTICS")
        print("=" * 40)

        total = len(self.contacts)
        favorites = sum(1 for c in self.contacts if c.is_favorite)

        # Group statistics
        group_stats = defaultdict(int)
        for contact in self.contacts:
            group_stats[contact.group] += 1

        print(f"Total Contacts: {total}")
        print(f"Favorite Contacts: {favorites}")
        print(f"Regular Contacts: {total - favorites}")

        print("\nContacts by Group:")
        for group, count in sorted(group_stats.items()):
            percentage = (count / total) * 100
            print(f"  {group}: {count} ({percentage:.1f}%)")

        # Birthday statistics (if any birthdays recorded)
        birthdays = [c for c in self.contacts if c.birthday]
        if birthdays:
            print(f"\nContacts with birthdays recorded: {len(birthdays)}")

    def export_to_csv(self):
        """Export contacts to CSV file"""
        if not self.contacts:
            print("No contacts to export!")
            return

        filename = input("Enter CSV filename (default: contacts.csv): ").strip() or "contacts.csv"
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=self.contacts[0].to_dict().keys())
                writer.writeheader()
                for contact in self.contacts:
                    writer.writerow(contact.to_dict())
            print(f"Contacts exported to '{filename}' successfully!")
        except Exception as e:
            print(f"Error exporting to CSV: {e}")

    def show_upcoming_birthdays(self):
        """Show contacts with birthdays in the next 30 days"""
        print("\n" + "=" * 40)
        print("UPCOMING BIRTHDAYS (Next 30 days)")
        print("=" * 40)

        today = datetime.now()
        upcoming = []

        for contact in self.contacts:
            if contact.birthday:
                try:
                    bday = datetime.strptime(contact.birthday, "%Y-%m-%d")
                    # Check if birthday is in next 30 days
                    bday_this_year = bday.replace(year=today.year)
                    if bday_this_year < today:
                        bday_this_year = bday.replace(year=today.year + 1)

                    days_until = (bday_this_year - today).days
                    if 0 <= days_until <= 30:
                        upcoming.append((contact, days_until))
                except ValueError:
                    continue

        if upcoming:
            for contact, days in sorted(upcoming, key=lambda x: x[1]):
                print(f"{contact.name}: {contact.birthday} (in {days} days)")
        else:
            print("No upcoming birthdays in the next 30 days.")


def main():
    """Main program loop"""
    contact_book = ContactBook()

    while True:
        print("\n" + "=" * 50)
        print("📒 PYTHON CONTACT BOOK")
        print("=" * 50)
        print("1. 📝 Add New Contact")
        print("2. 👁️  View All Contacts")
        print("3. 🔍 Search Contacts")
        print("4. ✏️  Update Contact")
        print("5. ❌ Delete Contact")
        print("6. 📊 View Statistics")
        print("7. 🎂 Upcoming Birthdays")
        print("0. 🚪 Exit")
        print("=" * 50)

        choice = input("Enter your choice (0-9): ").strip()

        if choice == '1':
            contact_book.add_contact()
        elif choice == '2':
            sort_option = input("Sort by (name/group/favorite): ").strip().lower()
            contact_book.view_all_contacts(
                sort_by=sort_option if sort_option in ['name', 'group', 'favorite'] else 'name')
        elif choice == '3':
            contact_book.search_contacts()
        elif choice == '4':
            contact_book.update_contact()
        elif choice == '5':
            contact_book.delete_contact()
        elif choice == '6':
            contact_book.view_statistics()
        elif choice == '7':
            contact_book.show_upcoming_birthdays()
        elif choice == '0':
            print("\nSaving contacts...")
            contact_book.save_contacts()
            print("Thank you for using Contact Book. Goodbye! 👋")
            break
        else:
            print("Invalid choice! Please enter a number between 0-9.")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()