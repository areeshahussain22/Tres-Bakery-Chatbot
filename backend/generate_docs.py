# generate_docs.py — Run once to generate 60 bakery documents
# Usage: python generate_docs.py

from pathlib import Path

DOCS_PATH = Path("./docs")
DOCS_PATH.mkdir(exist_ok=True)

docs = {

# ── MENU (10 docs) ──────────────────────────────────────────

"menu_cakes.txt": """
Tres Bakery Cake Menu

Chocolate Cake - $28
Rich, moist layered cake made with premium dark cocoa. Filled with chocolate ganache and frosted with buttercream. Serves 8-10 people. Shelf life 3 days refrigerated.

Vanilla Cake - $26
Light and fluffy classic sponge with Madagascar vanilla bean buttercream. Perfect for any occasion. Serves 8-10 people. Shelf life 3 days refrigerated.

Red Velvet Cake - $30
Deep-red layered cake with subtle cocoa flavour and tangy cream cheese frosting. Serves 8-10 people. Shelf life 3 days refrigerated.

Custom Cake - from $45
Requires 48 hours notice minimum. Choose your flavour, size, filling, frosting colour, and decorations. Price varies by complexity. Consultation available in store.

Wedding Cake - from $150
Requires 1 week notice minimum. Tiered designs available, multiple flavours per tier, custom decorations. Consultation strongly recommended. Call (555) 214-8830 to book.
""",

"menu_pastries.txt": """
Tres Bakery Pastry Menu

Butter Croissant - $3.50
French-style laminated dough with premium butter. Golden crisp exterior, soft flaky interior. Baked fresh each morning. Best consumed same day.

Almond Croissant - $4.50
Butter croissant filled with almond frangipane cream, topped with flaked almonds and powdered sugar. Best consumed same day.

Cinnamon Roll - $4.00
Soft, pillowy dough rolled with cinnamon sugar filling, topped with vanilla cream cheese glaze. Best consumed same day.

Danish - $4.00
Flaky laminated pastry with seasonal fruit or cream cheese filling. Varieties rotate daily. Best consumed same day.

Pain au Chocolat - $4.50
Classic French chocolate pastry, two dark chocolate batons wrapped in buttery laminated dough. Best consumed same day.

All pastries are baked fresh every morning. Shelf life is same day for best quality.
""",

"menu_cupcakes.txt": """
Tres Bakery Cupcake Menu

Vanilla Cupcake - $3.50 each
Classic vanilla sponge topped with swirled vanilla buttercream and sprinkles. Light and crowd-pleasing.

Chocolate Cupcake - $3.50 each
Rich chocolate sponge with chocolate fudge frosting. Intense cocoa flavour.

Strawberry Cupcake - $4.00 each
Fresh strawberry sponge with strawberry buttercream frosting. Made with real strawberries.

Cupcake 6-Pack - $19.00
Choose any combination of flavours. Ideal for small gatherings. Packaged in a gift box.

Cupcake 12-Pack - $35.00
Choose any combination of flavours. Ideal for parties and events. Packaged in a gift box.

Shelf life: cupcakes are best within 2 days. Store at room temperature or refrigerate.
""",

"menu_drinks.txt": """
Tres Bakery Drinks Menu

Coffee - $3.00
Freshly brewed drip coffee made from single-origin beans. Available black or with milk.

Latte - $4.50
Double espresso with steamed milk and light foam. Available in regular or large size.

Hot Chocolate - $4.00
Rich, creamy hot chocolate made with real cocoa. Topped with whipped cream on request.

All drinks are made to order. We use locally roasted coffee beans sourced from a nearby roaster.
Oat milk and almond milk are available as substitutes for an additional $0.50.
""",

"menu_full.txt": """
Tres Bakery Full Menu

CAKES
- Chocolate Cake: $28
- Vanilla Cake: $26
- Red Velvet Cake: $30
- Custom Cake: from $45 (48hr notice required)
- Wedding Cake: from $150 (1 week notice required)

PASTRIES
- Butter Croissant: $3.50
- Almond Croissant: $4.50
- Cinnamon Roll: $4.00
- Danish: $4.00
- Pain au Chocolat: $4.50

CUPCAKES
- Vanilla: $3.50
- Chocolate: $3.50
- Strawberry: $4.00
- 6-pack: $19.00
- 12-pack: $35.00

DRINKS
- Coffee: $3.00
- Latte: $4.50
- Hot Chocolate: $4.00

All prices inclusive of tax. Menu subject to seasonal changes.
Contact: (555) 214-8830 | hello@tresbakery.com
""",

"menu_seasonal_spring.txt": """
Tres Bakery Spring Specials

Available March through May while supplies last.

Lemon Raspberry Danish - $5.00
Lemon curd and fresh raspberry jam on flaky pastry, dusted with powdered sugar.

Strawberry Shortcake Cupcake - $4.50
Fresh strawberry sponge layered with whipped cream and strawberry compote.

Rose Vanilla Cake (seasonal custom) - from $55
Vanilla cake with rose-infused buttercream and edible flower decorations. 48hr notice required.

Earl Grey Latte - $5.00
Double espresso with Earl Grey-infused steamed milk.

Spring specials are limited quantity daily. We recommend calling ahead to reserve.
Contact: (555) 214-8830
""",

"menu_seasonal_summer.txt": """
Tres Bakery Summer Specials

Available June through August while supplies last.

Mango Passionfruit Danish - $5.00
Tropical fruit compote on crisp laminated pastry with vanilla cream.

Coconut Lime Cupcake - $4.50
Coconut sponge with lime buttercream and toasted coconut flakes.

Iced Latte - $4.50
Double espresso over ice with cold milk. Refreshing and smooth.

Berry Celebration Cake (seasonal custom) - from $60
Mixed berry compote filling with vanilla sponge and white chocolate frosting. 48hr notice required.

Summer specials are limited. Call to check availability: (555) 214-8830
""",

"menu_seasonal_autumn.txt": """
Tres Bakery Autumn Specials

Available September through November while supplies last.

Spiced Apple Danish - $5.00
Cinnamon-spiced apple compote on flaky pastry with caramel drizzle.

Pumpkin Spice Cinnamon Roll - $4.50
Classic cinnamon roll with pumpkin spice filling and maple cream cheese glaze.

Salted Caramel Cake (seasonal custom) - from $55
Vanilla sponge with salted caramel filling and caramel buttercream. 48hr notice required.

Chai Latte - $5.00
Spiced chai concentrate with steamed milk.

Autumn specials are limited quantity. Reserve yours: (555) 214-8830
""",

"menu_seasonal_winter.txt": """
Tres Bakery Winter Specials

Available December through February while supplies last.

Gingerbread Danish - $5.00
Gingerbread-spiced cream on flaky pastry with icing sugar dusting.

Peppermint Hot Chocolate - $4.50
Rich hot chocolate with peppermint syrup and mini marshmallows.

Yule Log Cake (seasonal custom) - from $65
Chocolate sponge rolled with cream filling, decorated as a traditional Christmas log. 1 week notice required.

Mulled Spice Cupcake - $4.50
Warming spiced sponge with cinnamon cream cheese frosting.

Winter specials sell out fast. Order early: (555) 214-8830
""",

"menu_pricing_guide.txt": """
Tres Bakery Pricing Guide

INDIVIDUAL ITEMS
Butter Croissant: $3.50
Almond Croissant: $4.50
Cinnamon Roll: $4.00
Danish: $4.00
Pain au Chocolat: $4.50
Vanilla Cupcake: $3.50
Chocolate Cupcake: $3.50
Strawberry Cupcake: $4.00
Coffee: $3.00
Latte: $4.50
Hot Chocolate: $4.00

MULTI-PACKS (savings vs individual)
Cupcake 6-pack: $19.00 (saves $2)
Cupcake 12-pack: $35.00 (saves $7)

CAKES
Chocolate: $28 | Vanilla: $26 | Red Velvet: $30
Custom: from $45 | Wedding: from $150

DELIVERY
Flat fee: $5.00 for orders within 10km
Minimum order for delivery: $25.00

ALTERNATIVE MILK SURCHARGE
Oat milk or almond milk: +$0.50
""",

# ── FAQS (15 docs) ──────────────────────────────────────────

"faq_ordering.txt": """
Frequently Asked Questions - Ordering

Q: How do I place an order?
A: You can order in store, by phone at (555) 214-8830, by email at hello@tresbakery.com, or through our chatbot.

Q: Can I order online?
A: Yes, our chatbot handles orders. For custom and wedding cakes, we recommend calling or emailing for a consultation.

Q: Do I need to pay in advance?
A: Walk-in orders are paid in store. Custom and wedding cake orders require a 50% deposit to confirm.

Q: Can I change my order after placing it?
A: Changes to standard orders can be made up to 24 hours before pickup. Custom cake changes depend on how far along production is.

Q: What is the minimum order for delivery?
A: The minimum order value for delivery is $25.00.

Q: How far in advance do I need to order a custom cake?
A: At least 48 hours for custom cakes. Wedding cakes require at least 1 week notice.

Q: Can I order for same-day pickup?
A: Yes for all standard menu items if they are available. Custom items cannot be same-day.
""",

"faq_delivery.txt": """
Frequently Asked Questions - Delivery

Q: Do you offer delivery?
A: Yes, we deliver within a 10km radius of the bakery.

Q: How much does delivery cost?
A: Delivery is a flat fee of $5.00 regardless of order size, for addresses within 10km.

Q: What is the minimum order for delivery?
A: The minimum order value is $25.00.

Q: How long does delivery take?
A: Typically 1-2 hours for standard orders. Custom cake delivery is scheduled at time of order.

Q: Can I track my delivery?
A: Call us at (555) 214-8830 with your Order ID for a status update.

Q: What areas do you deliver to?
A: We deliver within 10km of the bakery. If you are unsure, give us your postcode and we will confirm.

Q: Do you deliver on all open days?
A: Yes, delivery is available Tuesday through Sunday, 7:30 AM to 6 PM.
""",

"faq_custom_cakes.txt": """
Frequently Asked Questions - Custom Cakes

Q: What options are available for a custom cake?
A: You can choose flavour (chocolate, vanilla, red velvet), size (6-inch, 8-inch, 10-inch), filling, frosting colour, and basic decorations.

Q: How much does a custom cake cost?
A: Custom cakes start from $45. Final price depends on size, complexity, and decoration detail.

Q: How far in advance must I order?
A: At least 48 hours before pickup or delivery.

Q: Can I add a personalised message?
A: Yes, we can write a short message on any cake at no extra charge.

Q: Can I bring my own design or photo for inspiration?
A: Absolutely. Email your design to hello@tresbakery.com or show us in store.

Q: What sizes are available?
A: 6-inch (serves 6-8), 8-inch (serves 10-14), 10-inch (serves 16-20).

Q: Do you make photo cakes?
A: We do not print edible photos but can create hand-decorated designs inspired by a photo.
""",

"faq_wedding_cakes.txt": """
Frequently Asked Questions - Wedding Cakes

Q: How much does a wedding cake cost?
A: Wedding cakes start from $150. Final price depends on number of tiers, flavours, and decoration complexity.

Q: How far in advance must I order?
A: At least 1 week notice is required. For peak wedding season (May-September) we recommend 4-6 weeks.

Q: Can different tiers have different flavours?
A: Yes. Each tier can be a different flavour combination.

Q: Do you offer cake tasting sessions?
A: Yes. Contact us at hello@tresbakery.com or (555) 214-8830 to arrange a tasting.

Q: Do you deliver and set up wedding cakes?
A: Yes, wedding cake delivery and setup is available. Delivery fee applies based on distance.

Q: Can you make a gluten-free wedding cake?
A: We can accommodate some dietary needs. Please speak with our team directly as our facility handles gluten. We cannot guarantee a completely gluten-free environment.

Q: Do you provide cake stands or decorations?
A: We can supply a basic cake stand on request. Fresh flowers must be arranged separately with your florist.
""",

"faq_allergens.txt": """
Frequently Asked Questions - Allergens and Dietary Needs

Q: Do your products contain nuts?
A: Our facility handles nuts. We cannot guarantee any product is completely nut-free.

Q: Do you have gluten-free options?
A: Our facility handles gluten. We cannot guarantee gluten-free products. Customers with celiac disease should speak with staff directly.

Q: Do you have vegan options?
A: Some items can be adapted. Please ask staff about current vegan-friendly options.

Q: Do your products contain dairy?
A: Most of our products contain dairy (butter, cream, milk). Please ask staff for dairy-free alternatives.

Q: Do your products contain eggs?
A: Yes, most baked goods contain eggs.

Q: Can you accommodate severe allergies?
A: Customers with severe allergies must speak with our staff directly before ordering. We take allergies seriously but cannot guarantee a fully allergen-free environment.

Q: How do I report an allergic reaction?
A: Call us immediately at (555) 214-8830 or email hello@tresbakery.com. For a medical emergency, call 911 first.
""",

"faq_hours_location.txt": """
Frequently Asked Questions - Hours and Location

Q: What are your opening hours?
A: Tres Bakery is open Tuesday to Sunday, 7:30 AM to 6:00 PM. We are closed on Mondays.

Q: Are you open on public holidays?
A: Hours may vary on public holidays. Check our social media or call (555) 214-8830 for holiday schedules.

Q: Where are you located?
A: Contact us at hello@tresbakery.com or (555) 214-8830 for our full address.

Q: Is there parking available?
A: Yes, street parking is available outside the bakery.

Q: Do you have seating?
A: Yes, we have a small seating area inside for enjoying your purchase.

Q: What days are you closed?
A: We are closed every Monday.
""",

"faq_payments.txt": """
Frequently Asked Questions - Payments

Q: What payment methods do you accept?
A: We accept cash, credit cards (Visa, Mastercard, Amex), and contactless payments.

Q: Do you accept mobile payments?
A: Yes, Apple Pay and Google Pay are accepted in store.

Q: Is a deposit required for custom orders?
A: Yes, a 50% non-refundable deposit is required for custom and wedding cake orders.

Q: Can I get a refund?
A: Standard items can be refunded or exchanged if there is a quality issue. Custom orders are non-refundable once production has begun.

Q: Do you offer gift cards?
A: Yes, gift cards are available in store in amounts of $10, $25, $50, and $100.
""",

"faq_shelf_life.txt": """
Frequently Asked Questions - Shelf Life and Storage

Q: How long do cakes last?
A: Cakes last up to 3 days when refrigerated. Bring to room temperature 30 minutes before serving.

Q: How long do pastries last?
A: Pastries are best consumed on the day of purchase. Quality declines significantly after 24 hours.

Q: How long do cupcakes last?
A: Cupcakes are best within 2 days. Store at room temperature in a cool, dry place or refrigerate.

Q: How should I store a cake?
A: Refrigerate in an airtight container or covered box. Avoid storing near strong-smelling foods.

Q: Can I freeze Tres Bakery products?
A: Cakes can be frozen for up to 1 month if wrapped tightly. Pastries do not freeze well.

Q: What if my product has a quality issue?
A: Contact us immediately at (555) 214-8830 or hello@tresbakery.com and we will make it right.
""",

"faq_catering.txt": """
Frequently Asked Questions - Catering and Events

Q: Do you offer catering for events?
A: Yes, we offer catering packages for corporate events, birthday parties, weddings, and other functions.

Q: What is the minimum order for catering?
A: Catering orders have a minimum of $100. Contact us for a tailored quote.

Q: How far in advance must I book catering?
A: We recommend at least 1 week notice for catering orders. Peak periods may require more.

Q: Can you deliver catering orders?
A: Yes, delivery is included in catering packages within 10km. Beyond 10km, a fee applies.

Q: What items are available for catering?
A: Pastry platters, cupcake towers, cake slices, and drinks packages. Custom menus available on request.

Q: Can I get a quote for a corporate event?
A: Email hello@tresbakery.com with your event date, guest count, and requirements for a custom quote.
""",

"faq_loyalty.txt": """
Frequently Asked Questions - Loyalty Programme

Q: Do you have a loyalty programme?
A: Yes! The Tres Rewards programme gives you points for every dollar spent.

Q: How do I join?
A: Ask any staff member in store to sign you up. It is free to join.

Q: How do points work?
A: You earn 1 point for every $1 spent. Every 50 points earns you a $5 reward.

Q: Do points expire?
A: Points expire after 12 months of inactivity.

Q: Can I use points for custom cake orders?
A: Yes, reward credit can be applied to any purchase including custom cakes.

Q: Can I check my points balance?
A: Ask any staff member in store or call (555) 214-8830.
""",

"faq_gifts.txt": """
Frequently Asked Questions - Gifting

Q: Can I send a cake as a gift?
A: Yes. We can deliver to a recipient's address within our 10km delivery zone. Include a gift message at checkout.

Q: Do you offer gift wrapping?
A: Yes, decorative gift boxes and ribbon wrapping are available for cupcake packs and pastry boxes.

Q: Do you have gift cards?
A: Yes, gift cards available in store in $10, $25, $50, and $100 denominations.

Q: Can I include a personalised card?
A: Yes, we include a handwritten card with any gift order at no extra charge.

Q: Can I order a gift from overseas?
A: Unfortunately we only deliver locally within 10km. Overseas orders are not available.
""",

"faq_complaints.txt": """
Frequently Asked Questions - Complaints and Feedback

Q: What do I do if I have a complaint?
A: We are sorry to hear that. Please contact us as soon as possible at (555) 214-8830 or hello@tresbakery.com so we can resolve it quickly.

Q: What if I received the wrong order?
A: Call us at (555) 214-8830 immediately. We will arrange a replacement or refund.

Q: What if I had a bad reaction to a product?
A: Seek medical attention first if needed. Then contact us at (555) 214-8830 or hello@tresbakery.com. We take all health concerns very seriously.

Q: Can I speak to a manager?
A: Yes. Call (555) 214-8830 and ask for the manager. If unavailable, leave a message and we will call back within 24 hours.

Q: How do I leave a positive review?
A: We appreciate it! You can review us on Google or leave feedback at hello@tresbakery.com.
""",

"faq_general.txt": """
Frequently Asked Questions - General

Q: Is Tres Bakery a franchise?
A: No, Tres Bakery is an independent local bakery.

Q: Do you bake everything in house?
A: Yes. All products are baked fresh on-site daily.

Q: Do you use artificial preservatives?
A: No. We use only natural ingredients. This is why shelf life is short - it is a sign of quality.

Q: Do you source ingredients locally?
A: Yes where possible. Our coffee beans are locally roasted and dairy is from a nearby farm supplier.

Q: Do you do wholesale supply?
A: We do not currently offer wholesale. Contact us to discuss if interested.

Q: Are you on social media?
A: Yes. Search for Tres Bakery on Instagram and Facebook for updates, specials, and behind the scenes content.
""",

"faq_corporate.txt": """
Frequently Asked Questions - Corporate Orders

Q: Do you do corporate orders?
A: Yes. We supply pastry platters, cupcake boxes, and cake slices for corporate meetings and events.

Q: Can I get a recurring weekly order?
A: Yes, we offer standing weekly orders for corporate clients. Contact hello@tresbakery.com to arrange.

Q: Do you issue invoices?
A: Yes, invoices are available for corporate clients. Provide your company details when ordering.

Q: Is there a discount for large corporate orders?
A: Volume discounts may be available for regular large orders. Contact us to discuss.

Q: Can I get branded packaging for corporate events?
A: Branded packaging is not currently available but custom labels can be arranged on request.
""",

"faq_kids.txt": """
Frequently Asked Questions - Kids and Parties

Q: Do you make birthday cakes for children?
A: Absolutely! Custom cakes with fun themes and decorations are available from $45 with 48hr notice.

Q: Can you write a name on the cake?
A: Yes, personalised messages and names are included at no extra charge.

Q: Do you offer party packs?
A: Yes, our cupcake 12-pack ($35) is popular for kids parties. Custom party packs also available on request.

Q: Do you make cake pops or other party items?
A: Cake pops are not currently on our menu. We suggest cupcakes as a great alternative for parties.

Q: Can I bring in a theme for a kids cake?
A: Yes. Describe the theme when ordering or email a reference image to hello@tresbakery.com.
""",

# ── ALLERGEN & DIETARY (8 docs) ─────────────────────────────

"allergen_policy.txt": """
Tres Bakery Allergen Policy

Tres Bakery takes allergens seriously. Please read this policy carefully.

ALLERGENS PRESENT IN OUR FACILITY
Our kitchen handles the following allergens on a daily basis:
- Gluten (wheat flour is used in almost all products)
- Dairy (butter, milk, cream, cream cheese)
- Eggs (used in most baked goods)
- Nuts (almonds used in almond croissants and some custom cakes)
- Soy (may be present in some chocolate products)

CROSS-CONTAMINATION RISK
Because all products are made in the same kitchen using shared equipment, we cannot guarantee that any product is completely free from any allergen. Customers with severe or life-threatening allergies must speak with our staff directly before ordering.

WHAT TO DO IF YOU HAVE AN ALLERGY
Please inform staff of your allergy at the time of ordering. Our team will advise on the safest available options. For severe allergies, we recommend speaking with the bakery manager directly.

CONTACT
(555) 214-8830 | hello@tresbakery.com
""",

"allergen_gluten.txt": """
Tres Bakery - Gluten Information

Gluten is present in virtually all Tres Bakery products as wheat flour is our primary baking ingredient.

PRODUCTS THAT CONTAIN GLUTEN
- All cakes (chocolate, vanilla, red velvet, custom, wedding)
- All pastries (croissants, cinnamon rolls, danish, pain au chocolat)
- All cupcakes

GLUTEN-FREE OPTIONS
We do not currently offer certified gluten-free products. Our kitchen uses wheat flour throughout and we cannot guarantee a gluten-free environment.

ADVICE FOR CUSTOMERS
Customers with celiac disease or severe gluten intolerance should be aware of the significant cross-contamination risk and consult with our staff before ordering.

For more information: (555) 214-8830 | hello@tresbakery.com
""",

"allergen_nuts.txt": """
Tres Bakery - Nut Information

Nuts are used in some Tres Bakery products and are present in our kitchen.

PRODUCTS CONTAINING NUTS
- Almond Croissant (contains almonds - almond frangipane filling and flaked almonds on top)
- Some custom cakes may include nut elements on request

CROSS-CONTAMINATION
Because almonds are processed in our kitchen, all products carry a risk of nut cross-contamination. We cannot guarantee any product is nut-free.

ADVICE FOR CUSTOMERS WITH NUT ALLERGIES
Customers with nut allergies, especially severe or anaphylactic reactions, must inform staff before ordering. We strongly recommend speaking with our bakery manager directly.

Do NOT order the Almond Croissant if you have a nut allergy.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

"allergen_dairy.txt": """
Tres Bakery - Dairy Information

Dairy products are a core ingredient at Tres Bakery.

PRODUCTS CONTAINING DAIRY
- All cakes (butter in sponge, buttercream or cream cheese frosting)
- All pastries (butter is essential in our laminated doughs)
- All cupcakes (butter in sponge and frosting)
- Latte (milk)
- Hot Chocolate (milk)

DAIRY-FREE OPTIONS
We currently do not offer dedicated dairy-free baked goods. Our kitchen uses dairy throughout.

MILK ALTERNATIVES FOR DRINKS
Oat milk and almond milk are available as substitutes in lattes and hot chocolate for an additional $0.50.

ADVICE
Customers with dairy allergies or lactose intolerance should speak with our staff before ordering.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

"allergen_eggs.txt": """
Tres Bakery - Egg Information

Eggs are used in the vast majority of Tres Bakery baked goods.

PRODUCTS CONTAINING EGGS
- All cakes
- All cupcakes
- Most pastries

EGG-FREE OPTIONS
We do not currently have a dedicated egg-free product line. Cross-contamination is possible throughout our kitchen.

ADVICE
Customers with egg allergies should speak with our staff before ordering. We will advise on the safest available option.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

"dietary_vegan.txt": """
Tres Bakery - Vegan Information

Tres Bakery is not a vegan bakery. Most of our products contain dairy and eggs.

CURRENT VEGAN-FRIENDLY DRINKS
- Black Coffee ($3.00) - vegan as served
- Latte with oat milk or almond milk (+$0.50) - vegan-friendly

BAKED GOODS
Our standard baked goods all contain dairy and/or eggs. We do not currently offer a dedicated vegan pastry or cake line.

CUSTOM ORDERS
On special request, we may be able to adapt certain custom cake recipes to reduce animal products. Please call (555) 214-8830 or email hello@tresbakery.com to discuss.

ADVICE
We appreciate your dietary needs and are always looking to expand our offerings. Please speak with staff for the most current vegan options.
""",

"dietary_general.txt": """
Tres Bakery - General Dietary Information

Tres Bakery caters primarily to customers without specific dietary restrictions, but we are committed to transparency about our ingredients.

WHAT WE USE REGULARLY
- Wheat flour (gluten)
- Butter and cream (dairy)
- Eggs
- Almonds (in almond croissants)
- Sugar
- Dark chocolate

WHAT WE DO NOT USE
- Artificial preservatives
- Artificial colourings (we use natural food colouring where needed)
- Margarine (we use only real butter)

LABELLING
All products in our display case are labelled with main allergens. Ask staff for full ingredient lists for any item.

For dietary queries: (555) 214-8830 | hello@tresbakery.com
""",

"dietary_halal_kosher.txt": """
Tres Bakery - Halal and Kosher Information

HALAL
Tres Bakery is not certified halal. We do not use pork products in our baking. Our vanilla extract contains alcohol. We cannot confirm the halal status of all our ingredient suppliers.

KOSHER
Tres Bakery is not certified kosher. We mix dairy and other ingredients without separation.

ADVICE
Customers who require certified halal or kosher products should be aware that we do not hold these certifications. For specific queries, please contact us at (555) 214-8830 or hello@tresbakery.com.
""",

# ── CUSTOM & WEDDING CAKES (6 docs) ─────────────────────────

"custom_cake_guide.txt": """
Tres Bakery Custom Cake Guide

Custom cakes are available starting from $45. Here is everything you need to know.

NOTICE REQUIRED
Minimum 48 hours notice. For complex designs, 3-5 days is recommended.

AVAILABLE FLAVOURS
- Chocolate (dark cocoa sponge with chocolate ganache)
- Vanilla (classic sponge with vanilla buttercream)
- Red Velvet (red velvet sponge with cream cheese frosting)

AVAILABLE SIZES
- 6-inch round: serves 6-8 people - base price
- 8-inch round: serves 10-14 people - add $10
- 10-inch round: serves 16-20 people - add $20

CUSTOMISATION OPTIONS
- Frosting colour (any colour, specify when ordering)
- Personalised message (included free)
- Basic decorations: sprinkles, fondant shapes, fresh fruit (prices vary)
- Tiered design: add $15 per extra tier

ORDERING
Call (555) 214-8830, email hello@tresbakery.com, or order via our chatbot.
A 50% deposit is required to confirm the order.
""",

"custom_cake_design_tips.txt": """
Tres Bakery Custom Cake Design Tips

Here are some tips to help you get exactly the cake you want.

BE SPECIFIC ABOUT COLOURS
Tell us the exact colour you want for frosting. If possible, reference a colour code or describe it clearly (e.g., "pastel mint green" rather than just "green").

PROVIDE INSPIRATION
Email a photo or design reference to hello@tresbakery.com. We will do our best to recreate the style.

KEEP IT SIMPLE FOR SHORT NOTICE
If ordering with 48hr notice, keep the design simple. More complex designs need 3-5 days.

THINK ABOUT SERVING SIZE
- 6-inch: 6-8 people
- 8-inch: 10-14 people
- 10-inch: 16-20 people
Order slightly larger than you think you need.

WRITING ON CAKES
We write messages in buttercream. Keep messages under 20 characters for best results.

FRESH FLOWERS
If you want real flowers on your cake, arrange them with your florist and let us know at order time.
""",

"wedding_cake_guide.txt": """
Tres Bakery Wedding Cake Guide

Wedding cakes are available starting from $150. Here is our full guide.

NOTICE REQUIRED
Minimum 1 week. During peak wedding season (May to September) we recommend 4-6 weeks advance booking.

TIERS AND SIZING
- Single tier (serves up to 20): from $150
- Two tiers (serves up to 40): from $220
- Three tiers (serves up to 80): from $350
Each tier can be a different flavour.

AVAILABLE FLAVOURS
- Chocolate
- Vanilla
- Red Velvet
Mix and match per tier.

DECORATION STYLES
- Simple buttercream smooth finish (included)
- Textured buttercream (included)
- Fondant smooth finish (add $30)
- Fresh flowers (must be provided by your florist - we apply them)
- Handmade fondant flowers (add $20-$50 depending on quantity)

CONSULTATIONS
We strongly recommend a free consultation before finalising your wedding cake order. Book via (555) 214-8830 or hello@tresbakery.com.

DEPOSIT
50% non-refundable deposit required to confirm booking. Remainder due 3 days before the event.

DELIVERY AND SETUP
Delivery and setup available within 10km. Fee applies based on distance. Setup takes approximately 30 minutes.
""",

"wedding_cake_consultation.txt": """
Tres Bakery Wedding Cake Consultation

We offer free consultations for all wedding cake orders.

WHAT HAPPENS IN A CONSULTATION
- Discuss your wedding theme and cake vision
- Select flavour combinations (tasting available)
- Review tier sizes based on guest count
- Choose decoration style and colour palette
- Receive a detailed quote
- Book your date with a deposit

HOW TO BOOK
Call (555) 214-8830 or email hello@tresbakery.com with your wedding date and approximate guest count.

TASTING SESSION
We offer mini tasting portions of each cake flavour during the consultation so you can choose with confidence.

TIMELINE
We recommend booking your consultation at least 4 weeks before the wedding. Peak season (May-September) books fast.

WHAT TO BRING
- Inspiration photos or Pinterest board
- Guest count estimate
- Venue details (for delivery logistics)
- Budget range

Contact: (555) 214-8830 | hello@tresbakery.com
""",

"custom_cake_faq.txt": """
Tres Bakery Custom Cake Common Questions

Q: Can I request a flavour not on the menu?
A: Our standard flavours are chocolate, vanilla, and red velvet. Other flavours may be available for large custom orders - ask us.

Q: Can I have a multi-flavour cake?
A: Yes, for tiered cakes each tier can be a different flavour.

Q: How do I pay for a custom cake?
A: A 50% non-refundable deposit is required at time of order. The balance is due on pickup or delivery.

Q: What if I need to cancel?
A: Deposits are non-refundable. If you cancel more than 48 hours before, we will offer a store credit for the deposit amount.

Q: Can you copy a design I found online?
A: We can be inspired by a design but will create our own interpretation. We do not reproduce copyrighted characters exactly.

Q: Do you make character cakes?
A: We can create character-inspired cakes with hand-drawn fondant decorations. Contact us to discuss.

Q: How do I collect my cake?
A: Cakes are available for pickup during store hours (Tue-Sun 7:30AM-6PM). Bring your Order ID.
""",

"custom_cake_pricing.txt": """
Tres Bakery Custom Cake Pricing Breakdown

BASE PRICE
Custom cake starts from $45 for a 6-inch round cake.

SIZE UPGRADES
- 6-inch round (serves 6-8): base price
- 8-inch round (serves 10-14): +$10
- 10-inch round (serves 16-20): +$20

TIER UPGRADES
- Second tier: +$15
- Third tier: +$25

DECORATION UPGRADES
- Basic sprinkles or simple fondant shapes: included
- Fresh fruit decoration: +$5-$10
- Handmade fondant flowers: +$10-$30
- Fondant smooth finish: +$15
- Edible gold/silver leaf: +$20

PERSONALISED MESSAGE
Included free of charge.

DELIVERY
$5 flat fee within 10km, minimum order $25.

DEPOSIT
50% deposit required at time of ordering. Non-refundable.

For a custom quote: (555) 214-8830 | hello@tresbakery.com
""",

# ── DELIVERY & PICKUP (5 docs) ──────────────────────────────

"delivery_policy.txt": """
Tres Bakery Delivery Policy

DELIVERY AVAILABILITY
We deliver Tuesday through Sunday, 7:30 AM to 6:00 PM. No delivery on Mondays.

DELIVERY ZONE
We deliver within a 10km radius of the bakery. If you are unsure whether you are in our zone, contact us with your postcode.

DELIVERY FEE
A flat fee of $5.00 applies to all deliveries regardless of order size.

MINIMUM ORDER
The minimum order value for delivery is $25.00. Orders below this amount are pickup only.

DELIVERY TIME
Standard orders: delivered within 1-2 hours of confirmation.
Custom cake deliveries: scheduled at time of order.

TRACKING YOUR ORDER
Call (555) 214-8830 with your Order ID for a status update.

FAILED DELIVERY
If no one is home at time of delivery and no safe place is available, we will contact you to reschedule. A second delivery attempt may incur an additional fee.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

"pickup_policy.txt": """
Tres Bakery Pickup Policy

IN-STORE PICKUP
Pickup is available during all opening hours: Tuesday to Sunday, 7:30 AM to 6:00 PM.

HOW TO PICKUP
Bring your Order ID (6-character code provided at time of ordering) and a staff member will retrieve your order.

PRE-ORDER PICKUP
For custom cakes and pre-orders, your order will be ready at the agreed time. Please arrive within 30 minutes of your agreed pickup time.

LATE PICKUP
If you cannot collect at the agreed time, please call us in advance at (555) 214-8830. We will hold your order until closing time.

UNCOLLECTED ORDERS
Orders not collected within 24 hours of the agreed time may be released. Deposits are non-refundable in this case.

IDENTIFICATION
For large or high-value orders, staff may ask for a name or Order ID confirmation.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

"delivery_zones.txt": """
Tres Bakery Delivery Zone Information

We deliver within a 10km radius of Tres Bakery.

WITHIN DELIVERY ZONE
If your address is within 10km, you qualify for our $5 flat-fee delivery. Minimum order $25.

OUTSIDE DELIVERY ZONE
If you are outside our 10km zone, pickup is your option. Alternatively, contact us for large catering orders as extended delivery may be arranged at an additional fee.

HOW TO CHECK
Give us your postcode when ordering and we will confirm whether you are in our delivery zone. You can also ask our chatbot to check.

DELIVERY RESTRICTIONS
We do not deliver to PO boxes. A physical address is required.

CONTACT
Not sure if we deliver to you? Call (555) 214-8830 or email hello@tresbakery.com with your address.
""",

"packaging_policy.txt": """
Tres Bakery Packaging Policy

All Tres Bakery products are packaged carefully to ensure they arrive in perfect condition.

CAKE PACKAGING
Cakes are boxed in sturdy cardboard cake boxes with a non-slip base pad. Tiered cakes are doweled for transport stability.

PASTRY PACKAGING
Individual pastries are placed in paper bags. Multi-item pastry orders are packed in a flat pastry box.

CUPCAKE PACKAGING
Single cupcakes come in individual containers. 6-packs and 12-packs come in purpose-made cupcake boxes with individual cup holders.

GIFT PACKAGING
Decorative gift boxes and ribbon wrapping are available on request. Handwritten gift cards included at no charge.

ENVIRONMENTAL COMMITMENT
We use recyclable and compostable packaging where possible. We encourage customers to recycle or reuse packaging.

DELIVERY PACKAGING
For delivery, all items are secured to prevent movement. Cakes are never stacked. Drinks are sealed.
""",

"ordering_process.txt": """
Tres Bakery Ordering Process

HOW TO ORDER

Step 1: Choose your items from our menu.
Step 2: Tell us your items, quantity, and any customisation (flavour, size, message, etc.).
Step 3: Confirm your order and receive your Order ID.
Step 4: Pay in store (walk-in) or provide a deposit for custom orders.
Step 5: Collect in store or wait for delivery.

ORDER ID
Every order receives a unique 6-character Order ID (e.g., ABC123). Save this - you will need it to track or query your order.

MODIFYING AN ORDER
Contact us as soon as possible at (555) 214-8830 if you need to change your order. Changes to custom orders are not guaranteed once production has started.

CANCELLATIONS
Standard orders: cancel at least 2 hours before pickup. Custom orders: 50% deposit is non-refundable.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

# ── CATERING PACKAGES (5 docs) ──────────────────────────────

"catering_overview.txt": """
Tres Bakery Catering Services

Tres Bakery offers catering for corporate events, birthday parties, weddings, baby showers, and all special occasions.

MINIMUM ORDER
$100 minimum for catering orders.

NOTICE REQUIRED
Minimum 1 week for catering bookings. Peak periods require more notice.

WHAT WE OFFER
- Pastry platters
- Cupcake towers
- Cake slices platters
- Assorted pastry boxes
- Drinks packages (coffee, latte, hot chocolate)
- Custom cake centrepieces

DELIVERY
Delivery included within 10km for catering orders over $200. A fee applies for smaller orders or greater distances.

HOW TO BOOK
Email hello@tresbakery.com with your event date, expected guest count, and requirements. We will respond with a tailored quote within 24 hours.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

"catering_corporate.txt": """
Tres Bakery Corporate Catering

We supply fresh baked goods and drinks for corporate meetings, team events, and office celebrations.

POPULAR CORPORATE PACKAGES

Morning Meeting Package (serves 10): $85
- 10 assorted pastries (croissants, cinnamon rolls, danishes)
- Filter coffee service

Office Celebration Package (serves 20): $160
- 20 assorted pastries
- 1 x 8-inch custom cake with company message
- Coffee and hot chocolate service

Team Treat Box (serves 6): $45
- 6 assorted cupcakes
- 6 assorted pastries
- 6 coffees

INVOICING
Invoices available for all corporate clients. Provide your company name and billing address when ordering.

STANDING ORDERS
We offer recurring weekly orders for regular corporate clients. Contact us to discuss.

Contact: hello@tresbakery.com | (555) 214-8830
""",

"catering_parties.txt": """
Tres Bakery Party Catering

Make your celebration memorable with Tres Bakery's party catering.

BIRTHDAY PARTY PACKAGE (serves 20): $150
- 1 x custom birthday cake (8-inch, your choice of flavour and message)
- 20 assorted cupcakes
- 20 assorted pastries

KIDS PARTY PACKAGE (serves 12): $95
- 1 x themed custom cake (6-inch)
- 12 cupcakes (assorted)
- 12 cinnamon rolls

BABY SHOWER PACKAGE (serves 15): $120
- 1 x custom cake (7-inch, pastel colours)
- 15 assorted cupcakes
- 15 assorted pastries

ALL PACKAGES INCLUDE
- Decorative packaging
- Napkins and small plates
- Delivery within 10km ($5 fee applies)

CUSTOM PACKAGES
We can build a custom package for any event. Contact us with your needs.

Contact: hello@tresbakery.com | (555) 214-8830
""",

"catering_weddings.txt": """
Tres Bakery Wedding Catering

Beyond the wedding cake, Tres Bakery offers full wedding catering services.

WEDDING DESSERT TABLE (serves 50): from $350
- 3-tier wedding cake (centrepiece)
- 50 assorted cupcakes
- 50 assorted pastries
- Decorative display stands (on loan)

WEDDING MORNING TEA (serves 30): $200
- 30 assorted pastries
- 30 assorted cupcakes
- Coffee and hot chocolate service

WEDDING CAKE ONLY
Wedding cakes start from $150. See our Wedding Cake Guide for full details.

WHAT IS INCLUDED
- Delivery and setup within 10km
- Return of display stands after event
- Dedicated point of contact for your event

BOOKING
Contact hello@tresbakery.com with your wedding date, venue, and guest count for a personalised quote. Book at least 6 weeks in advance for peak season.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

"catering_faq.txt": """
Tres Bakery Catering FAQ

Q: What is the minimum order for catering?
A: $100 minimum.

Q: How much notice do you need?
A: At least 1 week. Peak periods (school holidays, Christmas, May-September weddings) require more.

Q: Do you deliver catering orders?
A: Yes, within 10km. Delivery is included for orders over $200. A fee applies for smaller orders.

Q: Can you cater outside your standard packages?
A: Yes. Email hello@tresbakery.com for a custom quote.

Q: Do you provide serving staff?
A: No, we do not provide serving staff. We deliver and set up the display.

Q: What if I need to cancel a catering order?
A: Cancellations more than 72 hours before the event will receive a 50% refund of deposit. Within 72 hours, deposits are non-refundable.

Q: Can I add or remove items from a package?
A: Yes, packages can be customised. Contact us to discuss your needs.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

# ── LOYALTY & CONTACT (6 docs) ──────────────────────────────

"loyalty_programme.txt": """
Tres Rewards Loyalty Programme

Earn points every time you shop at Tres Bakery and redeem them for free treats.

HOW IT WORKS
- Earn 1 point for every $1 spent
- Every 50 points = $5 reward credit
- No limit on points you can earn

HOW TO JOIN
Ask any staff member in store to sign you up. Free to join. No app required.

REDEEMING REWARDS
Tell staff your name at the counter. They will check your balance and apply reward credit to your purchase.

EXPIRY
Points expire after 12 months of account inactivity.

BONUS POINTS EVENTS
We run occasional double-points days. Follow us on social media or sign up to our email list to stay informed.

REWARD CREDIT
Reward credit can be applied to any purchase including custom cakes and catering orders.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

"contact_info.txt": """
Tres Bakery Contact Information

PHONE
(555) 214-8830
Available Tuesday to Sunday, 7:30 AM to 6:00 PM.

EMAIL
hello@tresbakery.com
We aim to respond within 24 hours on business days.

OPENING HOURS
Tuesday: 7:30 AM - 6:00 PM
Wednesday: 7:30 AM - 6:00 PM
Thursday: 7:30 AM - 6:00 PM
Friday: 7:30 AM - 6:00 PM
Saturday: 7:30 AM - 6:00 PM
Sunday: 7:30 AM - 6:00 PM
Monday: CLOSED

SOCIAL MEDIA
Find us on Instagram and Facebook: search Tres Bakery.

FOR URGENT ISSUES
Please call (555) 214-8830 during opening hours. For after-hours urgent matters, email hello@tresbakery.com and mark the subject as URGENT.
""",

"about_tres_bakery.txt": """
About Tres Bakery

Tres Bakery is a warm, independent local bakery passionate about quality baking and genuine hospitality.

OUR STORY
Tres Bakery was founded with a simple belief: great baking starts with great ingredients and real care. Everything we make is baked fresh on-site daily with no artificial preservatives.

OUR VALUES
- Quality: We use premium, locally-sourced ingredients wherever possible.
- Community: We are proud to be part of this neighbourhood and support local suppliers.
- Transparency: We are open about our ingredients and allergens.
- Warmth: Every customer is treated like a guest in our home.

OUR TEAM
Our small team of passionate bakers starts early every morning to ensure everything is fresh for you.

LOCALLY SOURCED
Our coffee is roasted by a local roaster. Our dairy comes from a nearby farm supplier. We prioritise local over mass-produced.

OPENING HOURS
Tuesday to Sunday, 7:30 AM to 6:00 PM. Closed Monday.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

"store_policies.txt": """
Tres Bakery Store Policies

GENERAL CONDUCT
We welcome all customers and expect respectful interactions with our team.

REFUND POLICY
- Standard items: Full refund or exchange if there is a proven quality issue. Contact us within 24 hours.
- Custom orders: 50% deposit is non-refundable. Refunds for quality issues are assessed case by case.
- Gift cards: Non-refundable.

QUALITY GUARANTEE
If you are unhappy with any product, contact us immediately at (555) 214-8830 or hello@tresbakery.com. We will always try to make it right.

HEALTH AND SAFETY
Our kitchen follows all local health and safety regulations. Regular inspections are conducted.

PRIVACY
Customer information shared for orders or CRM is stored securely and used only for order fulfilment and customer service. We do not sell customer data.

PHOTOGRAPHY
Customers are welcome to photograph their purchases for personal use and social sharing.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

"social_media_and_news.txt": """
Tres Bakery Social Media and Newsletter

FOLLOW US
Stay up to date with new menu items, seasonal specials, promotions, and behind-the-scenes content.

Instagram: @TresBakery
Facebook: Tres Bakery

WHAT WE POST
- Daily specials and limited items
- New seasonal menu announcements
- Event catering showcases
- Team and behind-the-scenes content
- Loyalty programme bonus point days

EMAIL NEWSLETTER
Sign up in store to receive our monthly newsletter with exclusive offers and early access to seasonal menus.

TAGGING AND SHARING
We love seeing your photos! Tag us @TresBakery and we may feature your post on our page.

REVIEWS
Happy with your experience? Leave us a Google review - it helps more customers find us and means a lot to our team.

Contact: hello@tresbakery.com | (555) 214-8830
""",

"gift_cards_and_gifts.txt": """
Tres Bakery Gift Cards and Gifting

GIFT CARDS
Gift cards are available in store in the following amounts:
- $10
- $25
- $50
- $100

Gift cards never expire and can be used on any purchase including custom cakes and catering.

GIFTING SERVICES
- Decorative gift boxes for cupcake packs and pastry boxes
- Ribbon wrapping on request
- Handwritten gift message card (free)
- Gift delivery within our 10km zone

GIFT DELIVERY
Send a cake or pastry box as a gift to someone within our delivery zone. Include recipient name, address, and your personal message when ordering.

CORPORATE GIFTS
Bulk gift card orders for corporate gifting are available. Contact hello@tresbakery.com for bulk pricing.

Contact: (555) 214-8830 | hello@tresbakery.com
""",

}

# Write all files
count = 0
for filename, content in docs.items():
    filepath = DOCS_PATH / filename
    filepath.write_text(content.strip(), encoding="utf-8")
    count += 1
    print(f"  ✓ {filename}")

print(f"\nDone. {count} documents written to {DOCS_PATH}/")