import db
from investment import sipsys, rdsys, fdsys


# ==============================
# ADD GOAL
# ==============================
def add_goal(user_id):
    if not db.user_exists(user_id):
        print("❌ Invalid User ID!")
        return

    name = input("Enter Goal Name: ")
    target = float(input("Enter Target Amount: "))
    years = int(input("Enter Duration (years): "))

    months = years * 12  # ✅ convert internally

    goal_id = db.add_goal_db(user_id, name, target, months)
    print(f"\n✅ Goal Added! Goal ID: {goal_id}")


# ==============================
# VIEW GOALS
# ==============================
def view_goals(user_id):

    goals = db.get_goals(user_id)

    if not goals:
        print("❌ No goals found!")
        return

    print("\n===== 🎯 YOUR GOALS DASHBOARD =====")

    for g in goals:
        goal_id, user_id, name, target, months, saved = g

        years = months / 12

        print("\n-------------------------------")
        print(f"Goal ID : {goal_id}")
        print(f"Name    : {name}")
        print(f"Target  : ₹{target}")
        print(f"Saved   : ₹{saved}")
        print(f"Duration: {round(years,1)} years")

        percent = (saved / target * 100) if target > 0 else 0
        print(f"Progress: {round(percent,2)}%")

        # =========================
        # SHOW INVESTMENTS
        # =========================
        invs = db.get_investments(goal_id)

        if invs:
            print("\n💼 Investment Details:")
            for i in invs:
                inv_years = i[4] / 12  # convert months → years

                print(f"""
   Plan Type      : {i[2]}
   Amount         : ₹{i[3]}
   Duration       : {round(inv_years,1)} years
   Rate           : {i[5]}%
   Total Invested : ₹{i[6]}
   Final Amount   : ₹{i[7]}
   Profit         : ₹{i[8]}
                """)
        else:
            print("💼 No investments yet")

    print("\n===============================\n")


# ==============================
# ADD SAVINGS + SMART ENGINE
# ==============================
def add_savings():

    try:
        user_id = int(input("Enter User ID: "))
    except:
        print("❌ Invalid input!")
        return

    goals = db.get_goals(user_id)

    if not goals:
        print("❌ No goals found!")
        return

    print("\nYour Goals:")
    for g in goals:
        years = g[4] / 12
        print(f"{g[0]} → {g[2]} ({round(years,1)} yrs)")

    try:
        goal_id = int(input("Enter Goal ID: "))
        monthly = float(input("Enter Monthly Saving: "))
    except:
        print("❌ Invalid input!")
        return

    # update savings
    db.update_savings(goal_id, monthly)

    # get updated goal
    goals = db.get_goals(user_id)
    selected = None

    for g in goals:
        if g[0] == goal_id:
            selected = g
            break

    if not selected:
        print("❌ Goal not found!")
        return

    target = selected[3]
    months = selected[4]
    saved = selected[5]
    years = months / 12

    print("\n===== GOAL PROGRESS =====")
    print(f"Saved Amount = ₹{saved}")
    print(f"Duration     = {round(years,1)} years")

    if saved >= target:
        print("🎉 Goal Achieved!")
        return

    remaining = target - saved
    print(f"\n❌ Remaining Amount: ₹{remaining}")

    # =========================
    # CALCULATE OPTIONS
    # =========================
    sip_amt = sipsys.calculate_sip(remaining, months)
    rd_amt = rdsys.calculate_rd(remaining, months)
    fd_amt = fdsys.calculate_fd(remaining, months)

    print("\n💡 SMART INVESTMENT SUGGESTION")
    print(f"🔹 SIP : ₹{sip_amt}/month for {round(years,1)} yrs")
    print(f"🔹 RD  : ₹{rd_amt}/month for {round(years,1)} yrs")
    print(f"🔹 FD  : ₹{fd_amt} (one-time)")

    # =========================
    # REALISTIC DECISION
    # =========================
    if sip_amt <= monthly:
        best = "SIP"
    elif rd_amt <= monthly:
        best = "RD"
    elif fd_amt <= (monthly * months):
        best = "FD"
    else:
        best = "NOT POSSIBLE"

    # =========================
    # NOT POSSIBLE
    # =========================
    if best == "NOT POSSIBLE":

        print("\n❌ Goal not achievable!")
        extra = (remaining / months) - monthly
        print(f"👉 Need ₹{round(extra,2)} more per month")

        print("\n💡 Suggestions:")
        print("1. Increase Monthly Saving")
        print("2. Increase Duration (years)")
        print("3. Skip")

        try:
            choice = int(input("Enter choice: "))
        except:
            print("❌ Invalid input!")
            return

        if choice == 2:
            new_years = int(input("Enter new duration (years): "))
            new_months = new_years * 12

            print("\n🔄 Recalculating...")

            sip_amt = sipsys.calculate_sip(remaining, new_months)
            rd_amt = rdsys.calculate_rd(remaining, new_months)

            print(f"New SIP: ₹{sip_amt}")
            print(f"New RD : ₹{rd_amt}")

        return

    print(f"\n🏆 BEST OPTION: {best}")

    if best == "SIP":
        invested, final, profit = sipsys.calculate_sip_details(monthly, months)
        rate = 12
        amount = monthly

    elif best == "RD":
        invested, final, profit = rdsys.calculate_rd_details(monthly, months)
        rate = 7
        amount = monthly

    else:
        invested, final, profit = fdsys.calculate_fd_details(fd_amt, months)
        rate = 6.5
        amount = fd_amt

    print("\n💼 Investment Result:")
    print(f"Total Invested : ₹{invested}")
    print(f"Final Amount   : ₹{final}")
    print(f"Profit         : ₹{profit}")

    print("\nSave this plan?")
    print("1. Yes")
    print("2. No")

    try:
        save = int(input("Enter choice: "))
    except:
        print("❌ Invalid input!")
        return

    if save == 1:
        db.add_investment(goal_id, best, amount, months, rate, invested, final, profit)
        print("✅ Investment saved!")
    else:
        print("❌ Plan not saved.")