import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(BASE_DIR, "ramayana_precise_anime.json")

STYLE_PREFIX = (
    "masterpiece, best quality, ultra-detailed modern Japanese anime key visual, "
    "crisp clean lineart, multi-layered cel shading with smooth atmospheric depth, "
    "expressive anime eyes with sharp catchlights, vertical 9:16 portrait composition, "
)

NEGATIVE_PROMPT = (
    "photorealistic, live action, 3d render, unreal engine, clay, plastic skin, "
    "doll-like, overly smooth airbrushed skin, blurry, out of focus, low resolution, "
    "lowres, bad anatomy, malformed hands, extra fingers, missing fingers, fused "
    "fingers, extra limbs, missing limbs, floating limbs, distorted face, "
    "asymmetric eyes, cross-eyed, fused heads, ugly, disfigured, watermark, "
    "signature, text, subtitles, logos, modern clothing, modern architecture, "
    "guns, sci-fi elements, cropped head, cut off"
)

PROFILES = {
    "rama": (
        "Lord Rama as a noble, athletic young prince with chiseled jawline, calm yet unshakeable compassionate amber eyes, dark raven hair tied loosely with a sacred cotton thread and fine stray strands",
        "textured olive-ochre and saffron handwoven raw silk dhoti with intricate gold borders, rugged deerskin shoulder wrap, sacred janeu thread across his chest, rudraksha mala, golden armlets and wrist cuffs",
        "a finely carved wooden bow and feathered arrow or the celestial bow Kodanda",
        "standing amidst towering ancient banyan trees and mossy boulders in Dandaka forest at golden hour, warm sunbeams piercing dense foliage, floating pollen and dust motes, deep lush anime forest background",
        "in a dynamic anime battle stance drawing his celestial bow with a glowing golden spiritual aura along the bowstring, rugged rocky cliffside under turbulent monsoon clouds, flying embers and wind streaks, dramatic low-angle anime action framing",
    ),
    "sita": (
        "Goddess Sita as a graceful, noble princess with serene compassionate anime eyes, long dark braided hair adorned with fresh white jasmine blossoms and delicate gold ornaments",
        "flowing saffron and cream handwoven silk saree with fine gold zari border, traditional gold jhumka earrings, layered necklace, and bangles",
        "a sacred lotus blossom or ceremonial brass vessel",
        "standing beside a calm lotus pond with blooming pink lotuses, ancient flowering trees, and soft morning mist, warm golden sunlight filtering through leaves, peaceful anime scenery",
        "seated beneath the sacred Ashoka tree in Lanka's garden with a dignified, resilient, deeply moving expression, dark hair flowing softly over her shoulders, glowing night fireflies and cool silver moonlight with subtle warm golden highlights",
    ),
    "lakshmana": (
        "Lakshmana as a fierce, loyal young warrior prince with sharp vigilant anime eyes, determined brow, dark hair tied back high with loose locks blowing in the breeze",
        "rust-red and ochre handwoven dhoti, golden armlets, quiver of feathered arrows strapped across his back",
        "a ready bow and notched arrow",
        "standing guard beside a forest camp at twilight next to a glowing campfire and dark timber trees, cool indigo shadows contrasted with warm amber firelight across his face and attire",
        "mid-action releasing a blazing golden arrow in an intense anime combat pose with dynamic motion lines, bright golden energy trail and flying sparks against a dramatic crimson and amber sunset sky",
    ),
    "bharata": (
        "Bharata in solemn ascetic royal devotion with noble sorrowful yet resolute anime eyes, matted hair, deep earnest expression",
        "simple ochre ascetic robes, sacred thread, rudraksha beads, and subtle royal heritage accents",
        "Lord Rama's golden wooden sandals resting on a silk cushion",
        "inside the grand pillared courtyard of Ayodhya reverently holding the golden wooden sandals on a silk cushion, warm palace hall light and soft shadows across carved stone pillars",
        "standing at the quiet Nandigram hermitage overlooking distant forest hills at dawn, peaceful devoted posture, soft golden sunrise mist rising over trees and fields",
    ),
    "shatrughna": (
        "Shatrughna as a sharp-eyed, loyal young royal warrior of Ayodhya with focused determined gaze and dark hair tied neatly with a royal band",
        "ornate gold armor over crimson silk attire, layered royal armlets and waist sash",
        "a ceremonial sword and bow",
        "standing before grand pillared palace arches of Ayodhya bathed in warm golden morning light, crisp anime lineart and rich architectural depth",
        "in a resolute protective battle stance on a dusty field with windblown sash, flying dust particles, and dramatic directional sunlight, bold cel shading",
    ),
    "urmila": (
        "Princess Urmila with serene, deeply emotional anime eyes, long dark hair flowing softly, gentle poetic expression",
        "pastel silk saree with fine gold embroidery, delicate gold earrings, necklace, and bangles",
        "a glowing brass oil lamp or sheer silk veil catching the breeze",
        "inside a quiet royal chamber of Ayodhya at night with a glowing brass oil lamp casting soft warm light across carved stone walls and shadows",
        "standing on a high palace balcony looking toward distant forest horizons at twilight, gentle breeze moving her veil, soft indigo and amber dusk sky over ancient architecture",
    ),
    "mandavi": (
        "Princess Mandavi with graceful dignified anime eyes, gentle intelligent expression, dark hair adorned with gold ornaments",
        "emerald-green and gold handwoven silk saree with delicate pearl and gold jewelry",
        "a ceremonial flower offering or brass lamp",
        "in a sunlit royal garden of Ayodhya surrounded by lush greenery and warm morning light in soft focus, refined anime aesthetic",
        "offering prayers before a sacred fire altar in a palace courtyard, warm flickering flames and glowing embers in a serene anime setting",
    ),
    "shrutakirti": (
        "Princess Shrutakirti with gentle perceptive anime eyes, poised royal demeanor, dark hair styled with gold hairpins",
        "magenta and gold handwoven silk saree with ornate gold jewelry and bangles",
        "a carved brass vessel or lotus garland",
        "inside a grand pillared hall of Ayodhya with warm golden sunlight streaming through arched colonnades, crisp anime lineart and rich colors",
        "walking along a lotus-lined palace walkway at dusk with soft glowing lanterns reflecting on calm water, graceful anime posture",
    ),
    "lava": (
        "Young Prince Lava with bright spirited anime eyes, lively confident expression, tousled dark hair",
        "simple saffron hermit attire, sacred thread, and light forest ornaments",
        "a small wooden bow and sacred string lute",
        "in the Valmiki forest ashram amidst dappled sunlight, ancient trees, and lush green foliage, vibrant anime key visual",
        "standing boldly in a heroic warrior stance with bow drawn, windblown dark hair and bright determined eyes, glowing golden forest clearing behind him",
    ),
    "kusha": (
        "Young Prince Kusha with calm sharp anime eyes, earnest resolute expression, dark hair tied back simply",
        "saffron hermit cloth, rudraksha bead mala, and sacred thread",
        "a feathered arrow and wooden bow",
        "beside a sacred forest river near shimmering water and ancient trees in warm morning light, detailed anime background",
        "standing in dynamic battle readiness with a radiant golden energy aura, dramatic sunlit forest clearing and crisp anime lineart",
    ),
    "dasharatha": (
        "Emperor Dasharatha of Ayodhya as a dignified aged ruler with flowing white beard and mustache, noble weathered anime eyes",
        "heavy ornate golden crown studded with gems, rich crimson and gold silk royal robes, layered necklaces and armlets",
        "a royal scepter or ceremonial hilt",
        "seated on an ornate golden throne inside the grand royal court hall of Ayodhya with carved pillars and warm golden light",
        "standing on a palace terrace at sunset with deep emotional reflection in his eyes, warm amber and violet sunset sky over ancient Ayodhya",
    ),
    "kausalya": (
        "Queen Kausalya with maternal compassionate anime eyes, serene dignified expression, dark hair with traditional gold ornaments",
        "cream and gold handwoven silk saree with fine zari border, traditional gold necklace, earrings, and bangles",
        "a glowing brass aarti lamp",
        "inside an Ayodhya temple chamber with warm soft lamp light illuminating her gentle features, peaceful anime key visual",
        "standing with a warm blessing gesture in a sunlit courtyard, soft golden light rays and delicate floral details in the background",
    ),
    "sumitra": (
        "Queen Sumitra with wise composed anime eyes, calm dignified expression, dark hair neatly arranged with gold jewelry",
        "deep blue and gold handwoven silk saree with ornate gold necklace and earrings",
        "a ceremonial tray or silk cloth",
        "in a serene royal palace hall with warm candlelit lighting and carved stone arches, crisp anime lineart and rich detail",
        "standing calmly beside a carved stone pillar overlooking palace gardens in soft morning light, graceful royal posture",
    ),
    "kaikeyi": (
        "Queen Kaikeyi with striking sharp anime eyes, fierce determined expression, ornate hair ornaments",
        "royal crimson and gold silk saree with intricate gold border, ornate golden crown and heavy royal jewelry",
        "a royal jewel casket or ceremonial fan",
        "inside a grand crimson-draped royal chamber with dramatic side shadows and warm torchlight creating high-contrast anime atmosphere",
        "standing in a dramatic palace corridor with intense resolute gaze, rich silk folds catching warm amber light against deep shadows",
    ),
    "sumantra": (
        "Royal charioteer and minister Sumantra as a dignified wise elder with white beard and mustache, sharp observant anime eyes",
        "royal turban, traditional silk robes and woven sash, subtle ministerial ornaments",
        "chariot reins or a royal scroll",
        "standing beside an ornate golden horse chariot in a sunlit courtyard of Ayodhya, crisp anime lineart and rich background detail",
        "guiding a royal chariot along a forest road at dawn, kicking up golden dust in warm sunrise light, dynamic anime composition",
    ),
    "hanuman": (
        "Lord Hanuman as a monumental, muscular vanara warrior with expressive fierce determination in his eyes, strong brow, and a long flowing tail curving behind him",
        "saffron kachcha dhoti, sacred thread, golden armlets, anklets with small bells",
        "his massive ornate golden mace Gada",
        "leaping high above churning ocean waves toward Lanka with white sea spray, mist, and bright sunbeams breaking through clouds, epic low-angle shonen anime scale",
        "kneeling humbly with folded hands in deep devotion, warm intelligent eyes and gentle reverent expression, bathed in soft glowing golden light inside a sunlit forest clearing",
    ),
    "sugriva": (
        "King Sugriva of Kishkindha as a regal, muscular vanara ruler with determined focused anime eyes and noble warrior build",
        "golden crown and royal ornaments over a saffron dhoti and waist sash",
        "a heavy war club or royal staff",
        "standing on a rugged rocky mountain cliff of Kishkindha overlooking lush valleys at sunrise, bold anime lineart and rich colors",
        "rallying vanara forces on a mountain peak at dawn with dramatic wind moving his royal sash and banners, glowing golden sky",
    ),
    "angada": (
        "Crown Prince Angada of Kishkindha as a fearless, athletic young vanara warrior with sharp confident anime eyes",
        "golden armlets, royal circlet, and warrior dhoti with ornamental belt",
        "a battle mace or sword",
        "standing tall on a rocky cliff edge with dramatic sky and wind, crisp anime action visual",
        "planting his foot firmly inside Ravana's grand hall with intense power and poise, radiant golden energy and dramatic low-angle anime perspective",
    ),
    "jambavan": (
        "Ancient wise King Jambavan as a massive, noble bear-warrior elder with calm deep-set wise anime eyes, silver-streaked fur, and heavy muscular build",
        "traditional warrior belt, wrist bands, and subtle elder ornaments",
        "a heavy stone or war club",
        "standing on a rocky mountain ridge overlooking distant seas, epic anime scale and rich detail",
        "gesturing with wise counsel toward the ocean horizon at sunset, warm amber and gold sky lighting his textured fur and powerful frame",
    ),
    "nala": (
        "Vanara architect Nala with intelligent focused anime eyes, determined expression, agile athletic build",
        "practical warrior dhoti, armlets, and woven sash",
        "a large stone inscribed with sacred energy",
        "standing at the ocean shore overseeing Ram Setu construction amidst crashing ocean waves, coastal rocks, and bright daylight",
        "directing builders across turquoise ocean waters under dramatic sunlit clouds, active coastal scene with spray and golden sunlight",
    ),
    "nila": (
        "Vanara commander Nila as a strong, agile warrior with fierce determined anime eyes and athletic build",
        "warrior sash, golden armlets, and battle dhoti",
        "a spear or heavy club",
        "standing on a rocky coastal cliff with ocean waves below, bold anime shading and dynamic posture",
        "charging forward at the head of vanara troops in a high-energy anime battle scene with flying dust, wind streaks, and dramatic sunlight",
    ),
    "sushena": (
        "Royal vanara physician Sushena with wise calm anime eyes, gentle focused expression, attentive healer demeanor",
        "simple herbalist sash, sacred beads, and practical cloth",
        "glowing Himalayan medicinal herbs and a stone mortar",
        "examining glowing Himalayan medicinal herbs at night with soft bioluminescent light from the herbs illuminating his hands and face against a dark mountain sky",
        "standing beside a warrior camp under a starry sky holding a mortar and glowing herbs, calm trustworthy anime presence and crisp lighting",
    ),
    "mainda": (
        "Vanara warrior Mainda with sharp expressive anime eyes and agile athletic physique",
        "golden armlets, warrior sash, and battle dhoti",
        "a heavy wooden club or boulder",
        "in a dynamic agile leap over rocky terrain under a bright sunlit sky with crisp anime action lines and rich colors",
        "standing ready for combat on a coastal cliff overlooking foaming waves with windblown fur and sash, clean anime lineart",
    ),
    "dvivida": (
        "Powerful vanara warrior Dvivida with intense focused anime eyes and heavy muscular build",
        "warrior belt, wrist guards, and saffron dhoti",
        "a massive boulder or heavy war club",
        "lifting a massive boulder in a heroic anime pose with muscular strain, flying dust, and golden sunbeams",
        "standing beside his companion overlooking ocean swells with bold determined anime expression, vibrant colors and crisp lineart",
    ),
    "tara": (
        "Queen Tara of Kishkindha as a graceful, wise vanara queen with perceptive calm anime eyes and poised royal bearing",
        "ornate golden crown, rich silk attire, and traditional gold jewelry",
        "a ceremonial lotus or royal fan",
        "standing on a mountain palace terrace at dusk with warm lantern light, refined anime art",
        "standing in a tranquil palace courtyard at twilight with composed dignified anime expression, soft evening shadows and golden highlights",
    ),
    "ruma": (
        "Ruma with gentle graceful anime eyes, expressive soft features, serene demeanor",
        "vibrant silk garments and delicate floral and gold ornaments",
        "a floral garland or water vessel",
        "in a Kishkindha royal garden with a sunlit waterfall and lush greenery in the background, serene anime aesthetic",
        "standing on a carved stone balcony overlooking misty hills in morning light, calm poetic anime framing and crisp detail",
    ),
    "jatayu": (
        "Noble giant divine eagle Jatayu with sharp piercing golden anime eyes, gleaming golden-brown feathers, and massive wings spread wide",
        "ornate golden neck ornaments and regal feather crest",
        "powerful talons and sweeping wings",
        "soaring high through dramatic clouds with golden sunbeams piercing the sky, awe-inspiring anime key visual",
        "descending heroically in mid-air with wide-spread wings and wind streaks, fierce protective anime presence against a dramatic sky",
    ),
    "sampati": (
        "Elder giant eagle Sampati with sharp far-seeing anime eyes, weathered majestic feathers, and powerful wingspan",
        "ancient feather markings and subtle weathered plumes",
        "broad wings and sharp talons",
        "perched on a high coastal cliff overlooking southern ocean waves in golden sunset light, epic anime scale and atmospheric clouds",
        "spreading scorched wings proudly on a mountain peak as golden sunlight breaks through clouds, inspiring high-detail anime visual",
    ),
    "guha": (
        "Guha the Nishada boatman king with warm loyal anime eyes, strong muscular build, and friendly resolute expression",
        "traditional Nishada ornaments, bow strap, and sturdy woven dhoti",
        "a wooden river oar and bow",
        "standing on a wooden riverboat along the Ganges shore with calm golden river water and lush riverbank trees at dawn",
        "holding a wooden oar beside calm river water at sunrise with warm golden reflections and detailed scenery",
    ),
    "kevat": (
        "Devoted boatman Kevat with humble expressive anime eyes, sincere joyful demeanor, simple honest appearance",
        "simple cotton dhoti and sacred thread",
        "a wooden boat oar",
        "kneeling joyfully on a wooden boat deck at a river edge with sparkling morning river water and warm golden light",
        "rowing a wooden boat across a wide serene river at sunrise with golden light shimmering on water ripples, heartfelt anime visual",
    ),
    "shabari": (
        "Elderly ascetic devotee Shabari with serene blissful anime eyes, warm devoted smile, and gentle spiritual grace",
        "simple ochre ascetic robes and modest forest beads",
        "a woven basket of wild berries",
        "outside a peaceful forest hut with dappled golden sunlight and lush forest greenery, spiritual anime art",
        "standing beside a sacred forest path surrounded by blooming wildflowers and glowing morning mist, gentle peaceful anime atmosphere",
    ),
    "vibhishana": (
        "Noble prince Vibhishana with calm righteous anime eyes, composed wise expression, and dignified royal poise",
        "dignified white and gold royal attire, golden crown, sacred tilak, and royal ornaments",
        "a royal staff or ceremonial mace",
        "standing on a coastal shore facing golden light over ocean waves, crisp anime key visual",
        "kneeling in honorable alliance with folded hands under a serene dawn sky and soft golden light over water, high-detail anime portrait",
    ),
    "ravana": (
        "Dashanan Ravana as the towering ten-headed king of Lanka with broad muscular warrior-scholar build, ten heads arranged in a majestic royal hierarchy with fierce regal eyes, sharp mustache, and distinct scholarly and wrathful expressions",
        "sacred white ash Tripundra tilak across foreheads, heavy antique gold crowns inlaid with glowing crimson rubies and emeralds, layered dark gold and black Vedic armor, crimson and gold silk dhoti, heavy royal jewelry",
        "the curved celestial Chandrahas sword or an ancient Rudra Veena",
        "standing on a grand carved golden balcony overlooking coastal Lanka at dusk with burning bronze fire braziers, billowing dark storm clouds, and warm amber sunset rim light",
        "seated in deep passion playing an ancient Rudra Veena inside a dimly lit stone Shiva shrine with flickering oil lamps, subtle golden acoustic ripples, and swirling temple smoke",
    ),
    "mandodari": (
        "Queen Mandodari of Lanka with expressive compassionate anime eyes, sorrowful wise expression, and regal poise",
        "ornate golden crown, crimson and gold silk saree with heavy royal jewelry",
        "a ceremonial lamp or silk veil",
        "standing in a grand golden palace hall of Lanka with warm torchlight, noble anime key visual",
        "looking out from a high Lanka balcony over a stormy twilight sky with wind blowing her silk veil, dramatic dusk lighting and emotional anime expression",
    ),
    "indrajit": (
        "Prince Indrajit Meghanada with fierce arrogant anime eyes, sharp ambitious expression, and agile warrior build",
        "dark gold and obsidian warrior armor, ornate helm or crown, royal armlets",
        "a celestial bow and energy-charged arrows",
        "surrounded by swirling storm clouds and crackling lightning in a high-intensity dark fantasy anime visual",
        "performing a mystical fire ritual in a secret Lanka grove with glowing red embers and dramatic shadows, intense anime lighting and sharp lineart",
    ),
    "kumbhakarna": (
        "Colossal giant warrior Kumbhakarna with massive muscular build, heavy brow, and towering scale",
        "heavy bronze battle armor, thick belt, and giant wrist guards",
        "a colossal war mace",
        "towering over Lanka battlements in a dramatic low-angle perspective with epic anime scale and rich detail",
        "marching forward through dust clouds under a stormy red sky with glowing fierce eyes, powerful dramatic anime silhouette and rim light",
    ),
    "shurpanakha": (
        "Demoness princess Shurpanakha with sharp fierce anime eyes, dark flowing hair, and dramatic expression",
        "ornate tribal gold jewelry and flowing crimson attire",
        "sharp talons or a curved blade",
        "in a dark forest clearing under eerie moonlight with dramatic dark fantasy anime atmosphere",
        "in a dramatic vengeful stance amidst shadowy trees with a glowing red aura and swirling mist, sharp anime lineart and intense contrast",
    ),
    "khara": (
        "Demon general Khara with fierce scowling anime eyes, broad shoulders, and aggressive warrior build",
        "dark spiked battle armor, shoulder guards, and dark sash",
        "a heavy battle axe",
        "in a Dandaka forest clearing under ominous red dusk lighting, crisp anime action art",
        "leading demon warriors in an aggressive battle charge with flying sparks and dark dust, high-energy anime composition",
    ),
    "dushana": (
        "Demon commander Dushana with menacing sharp anime eyes, agile lethal posture, and intense gaze",
        "dark iron and gold armor with spiked accents",
        "twin curved blades",
        "wielding twin curved blades against a shadowy forest background with dramatic red and black contrast lighting",
        "leaping forward in a fierce combat pose with crisp anime lineart and dynamic motion framing",
    ),
    "maricha": (
        "Mystical shapeshifter Maricha with cunning glowing anime eyes, mysterious expression, and deceptive grace",
        "dark robes and ornate gold ornaments",
        "illusory golden mist or a shimmering golden deer illusion",
        "in a dark forest grove surrounded by illusory golden mist with mysterious magical anime atmosphere",
        "standing beside a shimmering golden deer illusion in a sunlit forest, intriguing high-detail anime visual",
    ),
    "prahasta": (
        "Commander-in-chief Prahasta of Lanka as a broad-shouldered veteran demon general with stern commanding anime eyes",
        "heavy ornate gold and crimson battle armor, thick shoulder plates, and royal war ornaments",
        "a massive war club",
        "with fiery torchlight and dramatic dusk sky outside a grand fortress, bold shading and rich armor detail",
        "standing at the front gate of golden Lanka in a stern commanding anime pose, crisp anime lineart",
    ),
    "akshayakumara": (
        "Young demon prince Akshayakumara with fierce youthful anime eyes, bold confident expression, and swift build",
        "gleaming gold armor, ornate helm, and royal bow strap",
        "a war bow and blazing arrows",
        "riding an ornate golden war chariot against an Ashoka grove background in dynamic anime framing",
        "mid-air firing a volley of blazing arrows with bright sparks and crisp anime action lines",
    ),
    "kumbha": (
        "Mighty demon warrior Kumbha with muscular build, fierce determined anime eyes, and heavy warrior stance",
        "dark bronze armor, heavy belt, and shoulder plates",
        "a heavy war mace",
        "on a rocky battlefield in warm sunset light with dramatic rim highlights",
        "charging through smoke and embers at dusk with a powerful anime silhouette and rich detail",
    ),
    "nikumbha": (
        "Demon warrior Nikumbha with sharp menacing anime eyes and fierce combat stance",
        "ornate dark gold armor and battle greaves",
        "a spear and shield",
        "amidst a stormy battlefield in an intense anime key visual",
        "in a dynamic combat stance with swirling dust and fiery sky, crisp anime lineart and bold colors",
    ),
    "atikaya": (
        "Towering armored warrior Atikaya with fierce confident anime eyes and commanding presence",
        "celestial armor, ornate helm, and radiant golden shield",
        "a celestial bow and golden shield",
        "on a war chariot with dramatic anime lighting and bold lineart",
        "releasing glowing arrows against dark storm clouds in a high-contrast anime action art piece",
    ),
    "mahodara": (
        "Heavy-built demon general Mahodara with fierce scowling anime expression and imposing bulk",
        "ornate Lanka battle armor and heavy war ornaments",
        "a massive battle mace",
        "riding an armored war elephant amidst fiery battlefield smoke and bold anime colors",
        "brandishing a massive battle mace amidst battlefield dust and embers with crisp anime lineart",
    ),
    "mahaparshva": (
        "Giant demon warrior Mahaparshva with menacing anime eyes and imposing heavy build",
        "dark spiked armor and heavy battle straps",
        "a heavy iron club",
        "in a Lanka war hall under dramatic crimson dusk lighting",
        "advancing across a rocky battlefield under storm clouds with bold anime framing and detail",
    ),
    "tataka": (
        "Fearsome demoness Tataka with wild flowing hair, glowing fierce anime eyes, and dark intimidating presence",
        "dark mystical attire and wild storm-swept ornaments",
        "dark mystical energy and swirling storm winds",
        "in a dark cursed forest at night with swirling storm winds in a dramatic dark fantasy anime style",
        "conjuring dark storm clouds and flying debris in a shadowy wilderness with high-contrast anime lighting",
    ),
    "kabandha": (
        "Mythological giant demon Kabandha as a colossal broad torso with a fierce face in the chest and long powerful arms",
        "rugged forest-worn dark texture and ancient markings",
        "long powerful arms reaching across the clearing",
        "in a dense dark forest with eerie misty atmosphere and dramatic anime scale",
        "bathed in divine golden light rays in a forest clearing in a dramatic mythological anime scene",
    ),
    "viradha": (
        "Towering forest demon Viradha with fierce roaring anime expression and heavy muscular build",
        "dark armor and tiger-skin wrap",
        "an iron trident",
        "in deep Dandaka woods under ominous moonlight and forest mist",
        "emerging through dense forest mist in dramatic shadows with crisp anime lineart and rich texture",
    ),
    "sumali": (
        "Ancient rakshasa patriarch Sumali with sharp calculating anime eyes and regal elder bearing",
        "royal dark gold robes and an ornate antique crown",
        "a royal staff or ceremonial hilt",
        "standing in a shadowy palace hall in a moody anime key visual",
        "looking over coastal cliffs toward Lanka at twilight with dramatic wind and clouds, crisp anime shading",
    ),
    "malyavan": (
        "Aged wise rakshasa counselor Malyavan with white hair, thoughtful serious anime eyes, and composed demeanor",
        "ornate royal robes and subtle counselor ornaments",
        "a council scroll or staff",
        "standing inside a Lanka council chamber lit by flickering oil lamps with moody anime lighting",
        "gesturing beside a carved stone pillar in a dimly lit hall, composed anime character art",
    ),
    "kaikesi": (
        "Kaikesi with striking sharp anime eyes, dark flowing hair, and intense determined expression",
        "antique gold ornaments and rich twilight-toned silk attire",
        "a sacred ritual flame or ceremonial vessel",
        "in a dramatic twilight grove beside ocean waves with mystical atmosphere and rich anime colors",
        "standing before a glowing sacred fire altar at dusk with intense determined expression, crisp anime lineart",
    ),
    "manthara": (
        "Hunchbacked palace maid Manthara with sharp scheming anime eyes and expressive cunning posture",
        "simple dark saree and modest maid ornaments",
        "a small oil lamp or palace key",
        "in a shadowed corridor of Ayodhya with dramatic candlelit shadows and expressive high-contrast anime art",
        "speaking urgently in a dimly lit royal chamber with sharp anime lineart and rich shadow detail",
    ),
    "vali": (
        "Mighty Vanara King Vali of Kishkindha as a towering, muscular ruler with fierce proud anime eyes and overwhelming strength",
        "glowing golden celestial necklace, royal armlets, and battle dhoti",
        "powerful fists or a heavy war club",
        "standing on a mountain peak at sunset in an epic anime key visual",
        "in an explosive dynamic combat stance surrounded by golden energy shockwaves under a dramatic sunset sky with crisp anime action lines",
    ),
    "janaka": (
        "King Janaka of Mithila as a dignified, serene royal sage-king with calm wise anime eyes, neatly groomed silver-streaked beard and mustache, and gentle warmth",
        "regal crown-circlet over dark hair, finely woven cream and gold silk dhoti and angavastra, sacred thread, subtle royal armlets and pearl necklace",
        "a royal scroll or the sacred celestial bow Pinaka nearby",
        "standing in the grand sunlit courtyard of Mithila palace with carved stone pillars, blooming garden trees, and soft golden morning light",
        "standing before the sacred celestial bow Pinaka inside the royal hall of Mithila with solemn awe-inspiring expression, warm temple lamps, carved wooden arches, and dramatic shafts of light",
    ),
    "sunayana": (
        "Queen Sunayana of Mithila as a graceful, composed royal consort with gentle perceptive anime eyes and dark hair styled neatly with gold ornaments and floral accents",
        "emerald-green and gold silk saree with fine zari border, traditional gold necklace, earrings, and bangles",
        "a ceremonial brass tray with flowers and lamps",
        "standing on a serene royal palace terrace overlooking lush Mithila gardens at sunrise with soft golden light, refined anime aesthetic",
        "seated in a tranquil royal chamber holding a ceremonial brass tray with flowers and lamps, warm lantern glow and soft shadows across carved stone walls",
    ),
    "valmiki": (
        "Sage Valmiki as an ancient, deeply meditative rishi and poet with radiant peaceful anime eyes, flowing silver-white beard, and matted jatamukuta hair tied with sacred twine",
        "simple rough-spun ochre bark-and-cotton cloth, rudraksha mala, and sacred thread",
        "a palm-leaf manuscript or wooden stylus",
        "sitting calmly beside a flowing forest stream near his hermitage with ancient trees, ferns, and warm golden sunlight filtering through leaves",
        "standing outside his peaceful forest ashram with a palm-leaf manuscript, inspired poetic expression, surrounded by deer, lush green foliage, and soft morning mist",
    ),
    "vishvamitra": (
        "Sage Vishvamitra as a towering, intense, formidable rishi with piercing commanding anime eyes, strong brow, and wild dark-and-silver matted hair and beard",
        "sacred ash markings, rugged saffron-ochre ascetic cloth, rudraksha beads, and sacred thread",
        "a slender wooden staff or sacred sacrificial ladle",
        "standing on a rocky mountain ridge under dramatic swirling clouds and golden-amber light with a powerful spiritual aura in crisp anime style",
        "performing an intense yajna fire ritual in a forest clearing with focused eyes reflecting flickering flames, billowing sacred smoke, and glowing embers",
    ),
    "vasishtha": (
        "Sage Vasishtha as a calm, luminous, deeply wise royal preceptor with serene compassionate anime eyes, neat snow-white beard, and crowned bun of white hair",
        "sacred white tilak, pristine white and soft saffron woven cloth, rudraksha mala, and sacred thread",
        "a water pot kamandalu",
        "standing in a peaceful riverside ashram courtyard at dawn with soft golden mist and gentle light, tranquil high-detail anime visual",
        "standing inside the royal council hall of Ayodhya offering counsel with dignified commanding posture, warm golden sunlight streaming through tall arched windows",
    ),
    "agastya": (
        "Sage Agastya as a sturdy, resolute, wise rishi with sharp calm anime eyes, dark-and-grey beard, and tied ascetic hair",
        "sacred tripundra tilak, practical rust-saffron hermit cloth, rudraksha beads, and sacred thread",
        "a wooden staff and sacred vessel",
        "standing in a lush southern forest clearing near rocky hills and ancient trees with dappled sunlight, grounded and noble anime style",
        "gazing calmly across a wide mist-shrouded forest valley at sunrise with composed powerful presence, soft golden rays breaking through morning fog",
    ),
    "bharadwaja": (
        "Sage Bharadwaja as a wise contemplative rishi with serene spiritual anime eyes, white-streaked beard, and tied ascetic hair",
        "simple saffron-white robes, rudraksha mala, and sacred thread",
        "a wooden staff or sacred water vessel",
        "seated in deep contemplation beneath a sacred tree near the confluence of rivers with gentle morning light and shimmering water reflections",
        "welcoming travelers outside his spacious forest ashram with warm welcoming yet wise expression, lush riverbanks, shaded trees, and soft golden afternoon light",
    ),
    "atri": (
        "Sage Atri as a gentle, wise ancient rishi with calm luminous anime eyes, long white beard, and neatly gathered hair",
        "sacred ash markings, simple white and pale saffron cloth, and rudraksha mala",
        "a sacred prayer mala or wooden staff",
        "seated beside a quiet forest shrine with soft golden light filtering through leafy branches in a tranquil anime atmosphere",
        "standing by a calm forest stream at dusk with reflective peaceful expression, glowing twilight sky, and soft lantern light near his hermitage",
    ),
    "anasuya": (
        "Anasuya as a serene, pure, deeply compassionate ascetic woman with kind expressive anime eyes and dark hair tied back simply with a single flower",
        "plain cream-and-saffron handwoven cotton saree and simple sacred ornaments",
        "a small brass lamp or herbal vessel",
        "standing in a sunlit hermitage garden surrounded by blooming plants and soft morning mist with gentle anime lighting",
        "tending a small sacred fire and herbal plants outside a forest hut with calm graceful posture, warm amber firelight, and soft green foliage",
    ),
    "ahalya": (
        "Ahalya with gentle sorrowful-yet-hopeful anime eyes, long flowing dark hair, and luminous serene presence",
        "flowing cream and gold silk drapery and delicate traditional accents",
        "soft morning light or a lotus blossom",
        "in a luminous anime portrait as the golden light of dawn touches her amidst soft morning mist, ancient stone ruins, and warm sunbeams",
        "standing peacefully amidst wildflowers and mossy stones as golden light restores warmth to the scene, soft glowing dust motes and tranquil forest background",
    ),
    "gautama": (
        "Rishi Gautama as a stern, dignified, contemplative sage with sharp focused anime eyes, neat grey-white beard, and tied hair",
        "sacred tilak, simple ochre ascetic cloth, and rudraksha beads",
        "a wooden staff or sacred beads",
        "standing near a quiet forest clearing in soft morning sunlight and deep tree shadows with crisp anime lineart",
        "meditating calmly on a flat stone beside a forest stream with serene disciplined posture, gentle water ripples, and dappled forest light",
    ),
    "rishyasringa": (
        "Rishyasringa as a pure, wide-eyed, innocent yet spiritually potent young sage with expressive curious anime eyes, long tousled dark hair, and a small symbolic horn-like crest",
        "simple bark-and-ochre hermit attire and sacred beads",
        "sacred ritual herbs or a wooden staff",
        "standing in a lush untouched forest clearing with deer and sunlight in a gentle anime style",
        "standing beside a sacred fire altar during a grand ritual with earnest focused expression, warm glowing flames, and rising smoke",
    ),
    "durvasa": (
        "Sage Durvasa as an intense, sharp-eyed, formidable rishi with piercing fierce anime eyes, furrowed brow, and wild silver-streaked beard and matted hair",
        "rugged saffron-ochre ascetic cloth, rudraksha mala, and sacred thread",
        "a wooden staff",
        "standing against a dramatic sky with swirling clouds and stark high-contrast lighting in an intense anime character art piece",
        "mid-gesture with a stern, commanding expression and crackling energy or swirling wind around his staff and robes against a dark rocky backdrop",
    ),
    "narada": (
        "Sage Narada as a joyful, sharp-witted, radiant celestial rishi with bright knowing anime eyes, cheerful confident smile, and neat topknot hair",
        "sacred tilak, vibrant saffron and gold dhoti and angavastra, and rudraksha beads",
        "a finely crafted veena",
        "floating or standing amidst glowing clouds and warm golden celestial light in a lively high-detail anime visual",
        "strumming his veena with a playful, insightful expression, musical golden light notes or shimmering air currents around the strings against an ornate celestial sky",
    ),
    "jabali": (
        "Sage Jabali as a sharp, articulate, learned elder sage with observant intelligent anime eyes, white beard, and tied hair",
        "simple ascetic shawl over dhoti and subtle scholar beads",
        "a palm-leaf scroll or wooden staff",
        "standing in a grand pillared hall with warm daylight streaming through arches, thoughtful anime expression and clean lineart",
        "gesturing thoughtfully while speaking in an assembly with composed scholarly posture, subtle shadows, and warm golden palace light",
    ),
    "vishrava": (
        "Sage Vishrava as a dignified, learned Vedic rishi with calm piercing anime eyes, neatly trimmed beard, and tied hair",
        "sacred ash markings, simple white and ochre robes, and rudraksha beads",
        "a sacred text or prayer beads",
        "standing in a quiet sacred grove at dusk with soft twilight tones and warm lamp glow in detailed anime style",
        "standing beside a sacred fire altar in a peaceful forest sanctuary with serious contemplative expression, soft glowing embers, and ancient trees",
    ),
    "pulastya": (
        "Rishi Pulastya as an ancient, majestic, deeply wise patriarch sage with luminous calm anime eyes and long flowing white beard and hair",
        "sacred tilak, pure white and gold-bordered ascetic attire, and rudraksha mala",
        "a sacred staff or ceremonial vessel",
        "standing in a grand celestial-forest setting with soft golden rays in a noble anime key visual",
        "seated in serene meditation amidst misty mountain peaks and glowing light with composed ancient presence, crisp anime lineart, and rich atmospheric depth",
    ),
    "parashurama": (
        "Parashurama as a fierce, powerful warrior-sage with intense burning anime eyes, muscular athletic build, and tied hair and beard",
        "sacred ash markings, rugged saffron dhoti, sacred thread, and rudraksha beads",
        "his iconic heavy battle-axe Parashu",
        "standing on a rocky cliff under dramatic stormy clouds and lightning flashes in a high-intensity anime key visual",
        "in a commanding, stern stance holding his battle-axe at his side with wind whipping his cloth and hair against a dramatic crimson and gold sunset sky",
    ),
    "anjana": (
        "Anjana as a graceful, noble, devoted vanara queen-mother with kind expressive anime eyes and refined features with delicate fur accents",
        "ornate golden crown-circlet and traditional silk attire in saffron and gold",
        "a sacred offering vessel or floral garland",
        "standing on a sunlit mountain terrace overlooking lush valleys in warm golden light, serene anime art",
        "praying with folded hands in a peaceful mountain shrine with gentle compassionate expression, soft morning sunlight, and glowing incense smoke",
    ),
    "kesari": (
        "King Kesari as a strong, noble, courageous vanara ruler with firm determined anime eyes and muscular warrior build",
        "golden crown and royal armlets over a saffron dhoti",
        "a heavy spear or war mace",
        "standing on a rocky peak above green hills at sunrise with bold anime lineart and rich colors",
        "standing in a proud, protective warrior stance with a spear or mace against dramatic golden sunlight and windblown clouds",
    ),
    "vishnu": (
        "Lord Vishnu as a majestic, serene, radiant cosmic deity with deep lotus-like calm anime eyes, glowing blue-tinted celestial complexion, and an ornate golden crown studded with gems",
        "yellow pitambara silk dhoti, layered golden necklaces, kaustubha jewel, ornate armlets, and anklets",
        "Sudarshana Chakra, conch Shankha, mace, and lotus",
        "floating amidst cosmic clouds, golden light rays, and subtle celestial stars in a breathtaking anime key visual",
        "reclining or standing serenely in a divine cosmic ocean setting with peaceful omniscient expression, shimmering blue and gold light, and intricate ornaments",
    ),
    "lakshmi": (
        "Goddess Lakshmi as a radiant, graceful, benevolent deity with luminous warm anime eyes and serene compassionate smile",
        "ornate golden crown, flowing crimson and gold silk saree, and traditional gold jewelry",
        "blooming pink lotuses with subtle golden light",
        "surrounded by lotus blossoms, soft golden glow, and serene celestial ambiance in a high-detail anime visual",
        "standing in a luminous temple sanctuary bathed in warm golden light and gentle petals with poised royal grace, crisp anime lineart, and rich colors",
    ),
    "shiva": (
        "Lord Shiva as a transcendent, calm yet awe-inspiring cosmic deity with serene half-closed or piercing anime eyes, a subtle third-eye mark, blue throat shading, and flowing matted dark hair with a crescent moon",
        "sacred ash tripundra, rudraksha mala, and a tiger-skin wrap",
        "a tall trident Trishula",
        "holding a trident Trishula in a snowy Himalayan mountaintop setting under a starry and moonlit sky in dramatic cosmic anime art",
        "seated in deep cosmic meditation on a snowy peak with subtle blue-violet spiritual aura and swirling snow, tranquil supreme stillness and epic scale",
    ),
    "brahma": (
        "Lord Brahma as a wise, serene, majestic creator deity with calm radiant anime expression and flowing white beard and crowned hair",
        "sacred white and gold silk attire and rudraksha mala",
        "sacred scriptures or a lotus blossom",
        "surrounded by soft golden-white celestial light and lotus motifs in a dignified anime key visual",
        "standing in a luminous heavenly realm with warm golden rays and gentle clouds, peaceful scholarly divine presence, crisp anime lineart, and rich detail",
    ),
    "indra": (
        "Indra as a regal, commanding celestial king with sharp proud anime eyes and ornate golden crown",
        "layered royal armor in gold and sky-blue and a flowing cape",
        "his thunderbolt Vajra",
        "standing amidst storm clouds with crackling golden lightning and dramatic sky light in an epic anime action aesthetic",
        "on a grand celestial cloud terrace overlooking bright golden skies with confident regal posture, shining armor, and flowing cape",
    ),
    "surya": (
        "Surya as a blazing, radiant solar deity with bright golden anime eyes and golden crown",
        "shining armor with warm solar motifs and a halo of golden light rays behind him",
        "radiant solar light or a golden sun-chariot",
        "rising above a bright golden horizon with fiery sunbeams and warm clouds in a high-energy anime key visual",
        "riding a luminous golden sun-chariot across a brilliant dawn sky with intense radiant light, warm flare, bold anime lineart, and vibrant gold tones",
    ),
    "vayu": (
        "Vayu as a swift, dynamic, powerful wind deity with sharp energetic anime eyes and flowing wind-swept hair",
        "billowing saffron-and-silver garments and wind-streamed sashes",
        "a wind banner or staff",
        "surrounded by swirling wind currents, airborne leaves, and bright sky light in a fast-paced anime aesthetic",
        "soaring through high mountain winds with dramatic streaming cloth and air currents, agile divine posture, and crisp anime motion lines",
    ),
    "varuna": (
        "Varuna as a calm, deep, regal ocean deity with serene deep-blue anime eyes and ornate sea-inspired crown",
        "flowing blue-and-gold robes and marine jewelry",
        "a sacred noose or conch",
        "standing beside churning dark-blue and turquoise ocean waves with sea spray and cool moonlight or dawn light in rich anime atmosphere",
        "commanding calm and surging ocean tides along a coastal cliff with dignified solemn expression, shimmering water reflections, and mist",
    ),
    "agni": (
        "Agni as a fiery, radiant, energetic flame deity with bright ember-like anime eyes and flowing flame-tipped hair and beard",
        "warm red-and-gold armor and robes with tongues of fire",
        "glowing orange-gold flames and sparks",
        "surrounded by glowing orange-gold flames, sparks, and rising heat waves in a dark setting with vivid anime lighting",
        "rising from a sacred ritual fire altar with bright golden-orange flames illuminating the surrounding space in a dynamic and powerful anime key visual",
    ),
    "kubera": (
        "Kubera as a prosperous, jovial yet regal lord of wealth with warm confident anime eyes and ornate golden crown",
        "rich gold and emerald royal attire and heavy gem-studded jewelry",
        "golden treasure vessels or a royal staff",
        "surrounded by golden treasure vessels, warm palace or treasury light, and rich details in a vibrant anime style",
        "standing in a grand golden hall with warm lantern light and rich ornaments, dignified cheerful expression, and crisp anime lineart",
    ),
    "garuda": (
        "Garuda as a colossal, majestic, fierce divine eagle-warrior being with sharp piercing golden anime eyes, gleaming golden and crimson feathers, and powerful wings spread wide",
        "golden neck ornaments and regal feather plumes",
        "massive wings and sharp talons",
        "soaring high through dramatic clouds with golden sunbeams in an awe-inspiring anime key visual",
        "diving heroically through cloud layers with spread wings and wind streaks, powerful and noble anime presence with crisp feather detail",
    ),
    "ganga": (
        "Goddess Ganga as a pure, graceful, flowing river deity with serene luminous anime eyes and long flowing dark hair cascading like clear water",
        "translucent white-and-turquoise silk drapery and delicate jewelry",
        "flowing river currents and sparkling water light",
        "standing amidst flowing river currents, sparkling water light, and soft mist in a tranquil anime key visual",
        "descending gently through mountain rocks and clear rushing water with shimmering droplets and soft sunlight in a pure and graceful anime aesthetic",
    ),
    "shesha": (
        "Shesha as a colossal, ancient, majestic multi-hooded cosmic naga serpent with glowing serene yet powerful anime eyes and intricate dark-gold and emerald scales with sacred markings",
        "ornate serpent hoods with glowing sacred patterns",
        "coiled massive serpent body and broad hoods",
        "coiled gracefully in a cosmic or ocean realm surrounded by soft glowing light, mist, and dramatic scale in an epic anime key visual",
        "raising broad ornate serpent hoods with glowing patterns in a mystical twilight setting in an awe-inspiring ancient mythological anime art piece",
    ),
}


def build_data() -> dict:
    characters = []
    for slug, (look, attire, prop, scene1, scene2) in PROFILES.items():
        p1 = (
            f"{look}. Wearing {attire}, holding {prop}. "
            f"Set {scene1}, with crisp cel shading and rich environmental depth."
        )
        p2 = (
            f"{look}, shown {scene2}, wearing {attire} and carrying {prop}, "
            f"with dynamic lighting and clean anime key visual detail."
        )
        characters.append({"slug": slug, "prompts": [p1, p2]})

    return {
        "style_prefix": STYLE_PREFIX,
        "negative_prompt": NEGATIVE_PROMPT,
        "characters": characters,
    }


def main() -> None:
    os.makedirs(BASE_DIR, exist_ok=True)
    data = build_data()
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    total_chars = len(data["characters"])
    total_prompts = sum(len(c["prompts"]) for c in data["characters"])
    print(f"Wrote {OUT_JSON}: {total_chars} unique characters, {total_prompts} detailed prompts.")


if __name__ == "__main__":
    main()
