# 🛒 Supermarket Customer Behavior Prediction — Markov Chains

> Academic project — **Probabilistic Modeling** course

An interactive **Streamlit** application that models how customers move through a supermarket with a **discrete-time Markov chain**, then predicts their next aisle and the most visited aisles in the long run.

## ✨ Features

1. **Record customer paths** — click on the aisles (Fruits, Bakery, Dairy, Drinks...) in the order a customer visits them, from the **Entrance** to the **Checkout**. Random example customers can also be generated.
2. **Build the model automatically** — the app counts every transition *i → j* and computes the **transition matrix** *P*, where *P(i, j) = number of i → j moves / total moves leaving i*. The **Checkout** is an **absorbing state**.
3. **Visualize the chain** — a directed graph of the aisles, where each arrow shows its transition probability.
4. **Predict** — the most likely next aisle from the current one, and where the customer will be after *n* steps:

   $$\pi_n = \pi_0 \cdot P^n$$

5. **Long-run analysis** — the chain is looped (after the Checkout, a new customer enters) and the **stationary distribution** is computed by solving:

   $$\pi P = \pi, \qquad \sum_i \pi_i = 1$$

   This gives the share of visits for each aisle and the most visited one.

## 🧭 How it works

```mermaid
flowchart LR
    A["🧍 Customer paths<br/>Entrance → aisles → Checkout"] --> B["🔢 Transition counts<br/>i → j"]
    B --> C["📐 Transition matrix P"]
    C --> D["🔮 Prediction<br/>π₀ · Pⁿ"]
    C --> E["📊 Stationary distribution<br/>πP = π"]
```

## 🛠️ Tech stack

Python · Streamlit · NumPy · pandas · Matplotlib · NetworkX

## 🚀 Getting started

```bash
git clone https://github.com/zainab463/supermarket-markov-chain.git
cd supermarket-markov-chain
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser. Click **🎲 Charger un exemple** (*load an example*) in the sidebar to try it instantly.

> The interface is in French.

## 👩‍💻 Author

**Zainab Miladi** — [@zainab463](https://github.com/zainab463)
