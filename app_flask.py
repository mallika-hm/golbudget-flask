from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from functools import wraps
from db import init_db, register_user, login_user, add_goal_db, get_goals, update_savings, add_investment, get_investments

app = Flask(__name__)
app.secret_key = 'goalbudget-secret-key-change-in-production'

init_db()


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


# ── Auth Routes ───────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html', logged_in='user_id' in session)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email'].strip()
        password = request.form['password']
        user = login_user(email, password)
        if user:
            session['user_id']  = user[0]
            session['username'] = user[1]
            return redirect(url_for('dashboard'))
        return render_template('login.html', error='Invalid email or password.')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name     = request.form.get('name', '').strip()
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        if not (name and email and password):
            return render_template('register.html', error='All fields are required.')
        user_id = register_user(name, email, password)
        if user_id is None:
            return render_template('register.html', error='Email already registered. Please log in.')
        session['user_id']  = user_id
        session['username'] = name
        return redirect(url_for('dashboard'))
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ── Dashboard ─────────────────────────────────────────────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    goals   = get_goals(user_id)

    total_saved  = sum(g[5] for g in goals)   # saved column
    total_target = sum(g[3] for g in goals)   # target column

    all_investments = []
    total_invested  = 0
    total_returns   = 0
    monthly_sip     = 0

    for g in goals:
        invs = get_investments(g[0])
        for inv in invs:
            all_investments.append(inv)
            total_invested += inv[6]   # total_invested
            total_returns  += inv[8]   # profit
            if inv[2] == 'SIP':
                monthly_sip += inv[3]  # monthly amount

    return render_template('dashboard.html',
        username       = session['username'],
        goals          = goals,
        total_saved    = total_saved,
        total_target   = total_target,
        total_invested = total_invested,
        total_returns  = total_returns,
        monthly_sip    = monthly_sip,
        investments    = all_investments,
        active_goals   = len(goals)
    )


# ── Goal Setting ──────────────────────────────────────────────────────────────

@app.route('/goal-setting', methods=['GET', 'POST'])
@login_required
def goal_setting():
    user_id = session['user_id']

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add_goal':
            name   = request.form.get('name', '').strip()
            target = float(request.form.get('target', 0))
            months = int(request.form.get('months', 1)) * 12   # user enters years, store as months
            if name and target > 0:
                add_goal_db(user_id, name, target, months)

        elif action == 'add_savings':
            goal_id = int(request.form.get('goal_id'))
            amount  = float(request.form.get('amount', 0))
            if amount > 0:
                update_savings(goal_id, amount)

        return redirect(url_for('goal_setting'))

    goals = get_goals(user_id)
    return render_template('goal_setting.html',
        username = session['username'],
        goals    = goals
    )


# ── Investments ───────────────────────────────────────────────────────────────

@app.route('/investment', methods=['GET', 'POST'])
@login_required
def investment():
    user_id = session['user_id']
    goals   = get_goals(user_id)

    if request.method == 'POST':
        goal_id  = int(request.form.get('goal_id'))
        inv_type = request.form.get('inv_type')
        amount   = float(request.form.get('amount', 0))
        months   = int(request.form.get('months', 1)) * 12     # user enters years, store as months
        rate     = float(request.form.get('rate', 0))

        # Calculate returns
        if inv_type == 'SIP':
            # SIP compound formula: P * [((1+r)^n - 1) / r] * (1+r)
            r = (rate / 100) / 12
            if r > 0:
                final_amount = amount * (((1 + r) ** months - 1) / r) * (1 + r)
            else:
                final_amount = amount * months
            total_invested = amount * months

        elif inv_type == 'FD':
            # FD: P * (1 + r/4)^(4*t)  quarterly compounding
            t = months / 12
            final_amount   = amount * ((1 + (rate / 100) / 4) ** (4 * t))
            total_invested = amount

        elif inv_type == 'RD':
            # RD: monthly deposit, quarterly compounding
            r = (rate / 100) / 4
            n = months / 3
            final_amount   = amount * (((1 + r) ** n - 1) / r) * (1 + r / 4)
            total_invested = amount * months

        else:
            final_amount   = amount
            total_invested = amount

        profit = round(final_amount - total_invested, 2)

        add_investment(goal_id, inv_type, amount, months, rate,
                       round(total_invested, 2), round(final_amount, 2), profit)

        # Also update savings for the goal
        update_savings(goal_id, total_invested)

        return redirect(url_for('investment'))

    # Gather all investments with goal names
    investment_data = []
    for g in goals:
        invs = get_investments(g[0])
        for inv in invs:
            investment_data.append({
                'goal_name'     : g[2],
                'type'          : inv[2],
                'amount'        : inv[3],
                'months'        : inv[4],
                'rate'          : inv[5],
                'total_invested': inv[6],
                'final_amount'  : inv[7],
                'profit'        : inv[8],
            })

    return render_template('investment.html',
        username         = session['username'],
        goals            = goals,
        investment_data  = investment_data
    )
# ── Report ────────────────────────────────────────────────────────────────────
# Paste this into your app.py, just after the /investment route.
# No new imports needed — uses get_goals / get_investments you already have.

@app.route('/report')
@login_required
def report():
    user_id = session['user_id']
    goals   = get_goals(user_id)          # same call as in dashboard()

    all_investments = []
    total_invested  = 0
    total_returns   = 0
    monthly_sip     = 0

    for g in goals:
        invs = get_investments(g[0])      # per-goal, same as dashboard()
        for inv in invs:
            all_investments.append(inv)
            total_invested += inv[6]      # total_invested column
            total_returns  += inv[8]      # profit column
            if inv[2] == 'SIP':
                monthly_sip += inv[3]     # monthly_amount column

    return render_template('report.html',
        username       = session['username'],
        goals          = goals,
        investments    = all_investments,
        total_invested = total_invested,
        total_returns  = total_returns,
        monthly_sip    = monthly_sip,
        active_goals   = len(goals),
    )

if __name__ == '__main__':
    app.run(debug=True)