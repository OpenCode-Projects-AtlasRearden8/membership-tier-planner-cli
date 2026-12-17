Problem: Independent creators launching Patreon or Substack membership tiers have no quick way to know if a tier will actually make money after platform fees, payment processing, benefit delivery costs, and subscriber churn. Realistic example: a writer plans a $5/month "early-access chapters" tier on Substack, expects 200 subscribers, and assumes $1,000/month gross. After Substack's 10% platform fee and ~2.9% + $0.30 payment processing per subscriber, plus 5% monthly churn eroding the subscriber base, the tier nets far less than $1,000 and the time spent writing bonus chapters may not be worth it — but she only discovers this after launching, because she guessed the price in a spreadsheet.

Who: Independent authors, newsletter writers, podcasters, and niche educators planning their first Patreon or Substack membership tiers, especially creators with no finance background who currently guess prices.

Today: They copy competitor pricing, build fragile spreadsheets that ignore churn and platform-fee differences between Patreon and Substack, manually subtract fees, and launch tiers that turn out to be loss-making or chronically underpriced.

Alternatives: (1) Patreon's own help pages and fee calculator — only covers Patreon, ignores Substack entirely, does not model churn or benefit delivery cost, and cannot flag loss-making tiers. (2) Generic Google Sheets / Excel budget templates — flexible but require manual formula maintenance, have no scenario modeling, no net-income estimation, no loss flags, no Markdown/JSON export, and no way to draft benefit descriptions.

Why this wins: A small local-first Python CLI that models tier price, subscribers, benefits, platform fees (Patreon and Substack), payment processing, delivery cost, and churn scenarios side by side; estimates net monthly income; explicitly flags loss-making tiers; exports Markdown and JSON; optionally drafts benefit descriptions through a local Ollama/OpenAI-compatible endpoint with no API keys required; ships with a pytest suite and a plain-English README; not financial advice.

VERDICT: BUILD
