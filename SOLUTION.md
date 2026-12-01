# Solution (spoilers)

## Intended path

1. **Recon.** Open the site with Burp Suite's proxy (or Burp's built-in browser). Submit order `1001`.
   In **Proxy → HTTP history** you'll see the form sends:

   ```http
   POST /api/v1/order HTTP/1.1
   Content-Type: application/json

   {"order_id":"1001","role":"customer"}
   ```

   Breadcrumbs: the page source has the comment `admin tooling moved to the v2 API`, and
   `/robots.txt` disallows `/api/v2/`.

2. **Tamper with the role.** Send the request to **Repeater** and change `"role":"customer"` to
   `"role":"admin"`. The server answers `403`: *Admin requests are not served by v1. Use the v2 API.*

3. **Switch to v2.** Change the path to `/api/v2/order` (keep `role: admin`). Order `1001` now comes
   back with `admin_note: "Internal orders start at 0000."`

4. **Hit the vault.** Send `{"order_id":"0000","role":"admin"}` to `/api/v2/order`. The response
   contains a long `secret` string of hex.

5. **Decode in CyberChef.** Paste the secret and apply:
   **From Hex → From Base64 → ROT13** (CyberChef's *Magic* operation also finds the first two layers).

   Flag: `FIT{burp_r3p34t3r_m33ts_cyb3rch3f}`

## Why it works

The API trusts a client-controlled `role` field to make an authorization decision, and the
"hidden" v2 endpoint is only hidden by the front end not calling it. Encoding is not encryption:
layered hex/Base64/ROT13 only slows a player down.

## Automated check

```powershell
python solve.py http://127.0.0.1:5000
```
