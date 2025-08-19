# Page snapshot

```yaml
- banner:
  - navigation:
    - text: English - EN
    - link "TransPerfect":
      - /url: /
    - button:
      - img
- heading "Welcome to GlobalLink Please review your non-essential cookie settings" [level=4]
- paragraph: Your right to privacy is important to us. We want to offer you the option of disabling certain types of cookies that we use to personalize your GlobalLink experience.
- paragraph:
  - text: For more information, please visit our
  - link "Cookie page":
    - /url: /Consent/Cookies
  - text: .
- checkbox [checked] [disabled]
- strong: Required Cookies
- paragraph: Must be enabled for basic website functionality.
- group "Non-required cookies":
  - text: Non-required cookies
  - checkbox [checked]
  - strong: Functional Cookies
  - text: (May impact user experience if disabled)
  - paragraph: Include preferences such as username and selected language.
  - checkbox [checked]
  - strong: Analytics Cookies
  - text: (May delay troubleshooting if disabled)
  - paragraph: Help us monitor application performance, visitor interactions, and technical issues.
- button "Deny non-required"
- button "Accept selected"
- button "Accept all"
```