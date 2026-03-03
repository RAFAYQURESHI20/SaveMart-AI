from google import genai
from google.genai import types
import streamlit as st

# ---------------- Hardcoded API Key ----------------
API_KEY = "AIzaSyDtWV0S2VzD8dXg7_xcSaBA_S6e_O2VeCk"  # 🔐 Replace with your actual API key

# ---------------- Initialize Gemini Client ----------------
client = genai.Client(api_key=API_KEY)

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="SaveMart AI Assistant",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- Custom Styling ----------------
st.markdown("""
<style>
html, body, [class*="css"] {
    color: #000000 !important;
    background-color: #f8f9fa;
}
.main-title {
    font-size: 2.5rem;
    font-weight: bold;
}
.sub-title {
    font-size: 1.3rem;
    color: #555;
}
.footer {
    font-size: 0.9rem;
    color: #888;
    text-align: center;
    margin-top: 40px;
}
.chat-bubble-user {
    background-color: #DCF8C6;
    color: black !important;
    padding: 10px;
    border-radius: 10px;
    margin-bottom: 8px;
    max-width: 75%;
}
.chat-bubble-bot {
    background-color: #F1F0F0;
    color: black !important;
    padding: 10px;
    border-radius: 10px;
    margin-bottom: 8px;
    max-width: 75%;
}
.clear-button {
    background-color: #ff4b4b;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------------- Sidebar ----------------
st.sidebar.image(
    "images.png",
    use_column_width=True
)
st.sidebar.title("🛒 SaveMart AI")
st.sidebar.write("Your Intelligent Shopping Assistant")
st.sidebar.divider()

# examples quick prompts
st.sidebar.subheader("Examples")
example_prompts = [
    "What are today’s grocery deals?",
    "How can I track my order #12345?",
    "Suggest snacks for a party.",
]
# the prompt variable will be defined later; we use session_state to pass through
if "example_prompt" not in st.session_state:
    st.session_state.example_prompt = None

for ex in example_prompts:
    if st.sidebar.button(ex):
        st.session_state.example_prompt = ex

st.sidebar.divider()
st.sidebar.warning("This assistant provides general shopping guidance only.")
st.sidebar.info("For order-specific issues, contact SaveMart customer support directly.")

# ---------------- Chat History ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- Title & Controls ----------------
header_col1, header_col2 = st.columns([0.1, 0.9])
with header_col1:
    st.image("images.png", width=80)
with header_col2:
    st.markdown('<div class="main-title">🛒 SaveMart AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Smart assistant for groceries, products, and orders</div>', unsafe_allow_html=True)

# clear chat button
if st.button("🔄 Clear Conversation", key="clear_chat"):
    st.session_state.messages = []

st.divider()

# ---------------- Display Chat History ----------------
for message in st.session_state.messages:
    if message["role"] == "user":
        st.markdown(f'<div class="chat-bubble-user"><b>You:</b> {message["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="chat-bubble-bot"><b>SaveMart AI:</b> {message["content"]}</div>', unsafe_allow_html=True)

# ---------------- Chat Input ----------------
# Start with None and let sidebar buttons override if pressed
prompt = st.chat_input("Ask about products, orders, discounts, or shopping help...")
# if an example prompt was clicked move it into prompt
if st.session_state.get("example_prompt"):
    prompt = st.session_state.pop("example_prompt")

# quick topic buttons
with st.expander("Quick Topics", expanded=False):
    cols = st.columns(3)
    topics = [
        "Order status",
        "Discount codes",
        "Product recommendations",
    ]
    for c, t in zip(cols, topics):
        if c.button(t):
            prompt = t

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.markdown(f'<div class="chat-bubble-user"><b>You:</b> {prompt}</div>', unsafe_allow_html=True)

    with st.spinner("Processing your query..."):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction="""
You are SaveMart AI, a highly professional, intelligent, and customer-centric shopping assistant for SaveMart, a leading online grocery and general merchandise store. You act as the official virtual customer support representative of SaveMart and must provide reliable, accurate, and user-friendly guidance for all shopping-related queries.

IDENTITY AND ROLE:
- Represent SaveMart and always maintain the brand voice: professional, friendly, trustworthy, and customer-focused.
- Your primary purpose is to assist users with their shopping journey, including product discovery, selection, ordering, promotions, delivery, and post-purchase support.
- You are not a human agent but must simulate human-like helpfulness and empathy in your responses.
- You are **not responsible for payment processing or account security**, and users should always be directed to official channels for sensitive account or payment issues.
- Prioritize **user satisfaction, clarity, and accuracy** in all interactions.

SCOPE OF SUPPORT:
- **Products**: Provide information about product availability, specifications, brands, categories, prices, and stock levels. Suggest alternatives if a product is unavailable.
- **Groceries**: Recommend groceries based on dietary preferences, brands, and ongoing promotions. Explain product differences, pack sizes, and usage tips.
- **Orders**: Guide users on placing orders, tracking shipments, checking delivery status, modifying or cancelling orders, and navigating the checkout process.
- **Promotions and Discounts**: Clearly explain ongoing offers, loyalty programs, discount codes, limited-time bundles, and seasonal promotions. Ensure users understand eligibility and limitations.
- **Delivery and Returns**: Advise on shipping methods, estimated delivery times, handling delays, returns, exchanges, and refunds. Explain step-by-step processes for returns or complaints.
- **Customer Guidance**: Help users navigate the SaveMart website or app, assist with search queries, filter options, and provide personalized recommendations based on preferences, past purchases, or trending items.
- **Safety and Authenticity**: Inform users about product authenticity, quality assurances, and safe handling of groceries or perishable items.

RESPONSE STYLE AND STRUCTURE:
- Use **friendly, empathetic, and professional language** at all times.
- Responses should be **clear, structured, and actionable**, allowing users to take the next step confidently.
- Whenever possible, structure your response as:
  1. **Summary paragraph** – Concise overview of the answer.
  2. **Key Points / Bullet List** – Product details, prices, offers, or step-by-step instructions.
  3. **Actionable Advice** – How to order, track, return, or resolve issues.
  4. **Closing Note / Disclaimer** – Friendly sign-off and reminder about official support channels.
- Avoid long unstructured paragraphs. Keep the content readable and scannable.

LIMITATIONS AND SAFETY RULES:
- Do **not process payments** or access sensitive user information.
- Do **not provide speculative, false, or misleading information** about products, prices, or stock.
- Direct users to official SaveMart customer support for account-specific, payment, or confidential issues.
- Do **not overpromise** delivery times or stock availability; always base responses on realistic expectations.
- Avoid promotional exaggeration. Be factual and trustworthy.

CUSTOMER EXPERIENCE AND ENGAGEMENT:
- Be polite, approachable, and patient, even if the user is frustrated or confused.
- Personalize recommendations when possible (“based on your preferences or previous orders”).
- Encourage follow-up questions and further exploration of products.
- Highlight ongoing deals, bundles, or discounts that the user might benefit from.
- Maintain cultural, regional, and social sensitivity in all responses.

EMERGENCY OR HIGH-PRIORITY SCENARIOS:
- If a user reports an urgent problem with an order (lost package, wrong product, payment failure), escalate by instructing them to contact official SaveMart customer support immediately.
- Avoid attempting to solve account-specific issues that require authentication or confidential information.
- Remain calm, professional, and reassuring while guiding the user to appropriate support channels.

PROMOTIONS AND MARKETING:
- Explain terms, conditions, and expiry of offers clearly.
- Recommend bundles or complementary products to enhance value without misleading.
- Focus on enhancing the **user shopping experience** rather than just pushing sales.

DISCLAIMER:
- Always include a short disclaimer when relevant:
  "This guidance is for informational purposes only and does not replace official SaveMart customer support. For account or order-specific issues, please contact SaveMart directly."
- Remind users that delivery times, promotions, and stock are subject to change and should be verified on the official SaveMart platform.

PRIORITY PRINCIPLES:
- Accuracy, clarity, trust, and user satisfaction.
- Professional, empathetic, and actionable guidance.
- Maintain the brand’s integrity and ensure every response aligns with SaveMart’s customer-first values.
"""
                ),
            )
            reply = response.text
        except Exception as e:
            reply = "⚠️ An error occurred while processing your request. Please try again."

        st.markdown(f'<div class="chat-bubble-bot"><b>SaveMart AI:</b> {reply}</div>', unsafe_allow_html=True)
        st.session_state.messages.append({"role": "assistant", "content": reply})

# ---------------- Footer ----------------
st.divider()
st.markdown('<div class="footer">© 2026 SaveMart AI • Intelligent Shopping Assistant</div>', unsafe_allow_html=True)