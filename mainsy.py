import db
import goalsyst


def main():
    db.init_db()

    while True:
        print("\n===== GOAL SYSTEM =====")
        print("1. Create User")
        print("2. Add Goal")
        print("3. View Goals")
        print("4. Add Savings")
        print("5. Exit")

        choice = int(input("Enter choice: "))


        # ======================
        # CREATE USER
        # ======================
        if choice == 1:
            user_id = db.create_user()
            print(f"✅ Your User ID: {user_id}")

        # ======================
        # ADD GOAL
        # ======================
        elif choice == 2:
            try:
                user_id = int(input("Enter User ID: "))
                if not db.user_exists(user_id):
                    print("❌ User not found! Create user first.")
                else:
                    goalsyst.add_goal(user_id)
            except ValueError:
                print("❌ Invalid input!")

        # ======================
        # VIEW GOALS
        # ======================
        elif choice == 3:
            try:
                user_id = int(input("Enter User ID: "))
                if not db.user_exists(user_id):
                    print("❌ User not found!")
                else:
                    goalsyst.view_goals(user_id)
            except ValueError:
                print("❌ Invalid input!")

        # ======================
        # ADD SAVINGS
        # ======================
        elif choice == 4:
            goalsyst.add_savings()

        # ======================
        # EXIT
        # ======================
        elif choice == 5:
            print("👋 Exiting...")
            break

        else:
            print("❌ Invalid choice!")


if __name__ == "__main__":
    main()