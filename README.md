# CYB3801_CTF: Panther Order Tracker

A web CTF challenge where a modified API call has to be made with **Burp Suite** to return the
flag, which then has to be decoded with **CyberChef**.

## Challenge prompt (give this to players)

> The Panther Store's new order tracker only shows customers their own order status.
> Rumor has it the developers left some admin tooling behind. Find the internal order and
> recover the flag.
>
> Flag format: `FIT{...}`

## Tools

- Burp Suite (Proxy + Repeater)
- CyberChef
- Python / Flask (to host the challenge)

## How it works

- A web form takes an order number and, on submit, calls `POST /api/v1/order` with a JSON body.
- The player has to work out the right call to make: change the request's role, switch the
  API version, and request the internal order.
- The response contains a layered-encoded flag that has to be decoded with CyberChef.

Full walkthrough: [SOLUTION.md](SOLUTION.md) (spoilers).

## Running it

With Docker:

```bash
docker compose up --build
```

Or locally with Python 3.9+:

```bash
pip install -r requirements.txt
python app.py
```

Then browse to <http://127.0.0.1:5000>. Set a custom flag with the `FLAG` environment variable.

Check that the challenge can be solved:

```bash
python solve.py http://127.0.0.1:5000
```

> Intentionally insecure. Run it locally or on an isolated lab network only.
