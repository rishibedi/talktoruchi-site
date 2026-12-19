// First Home GTA: the ONLY file you need to edit to connect the forms.
// Webhook contract: POST JSON. The page treats the submit as successful only when
// the response is 2xx AND the JSON body contains {"ok": true}. Anything else shows
// an error and fires NO analytics event.
window.FIRST_HOME_CONFIG = {
  // n8n WF10 production webhook (First Home leads to Follow Up Boss).
  webhookUrl: "https://automation.talktoruchi.ca/webhook/first-home-lead",

  // TODO: optional. GA4 measurement ID (e.g. "G-XXXXXXXXXX"). Blank = no analytics script is loaded.
  gaMeasurementId: "",

  // Shown if a submission fails.
  fallbackPhone: "416-910-3726",
  fallbackEmail: "ruchi@ruchibedi.com",

  // Projects page: a project shows only if permission_to_advertise is true and
  // last_verified is no older than this many days.
  maxVerifiedAgeDays: 7
};
