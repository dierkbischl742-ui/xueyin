# -*- coding: utf-8 -*-
"""Body-painting style catalog.

Pure-python data module: no ComfyUI imports, so it can be unit-tested
outside a running ComfyUI.

Each style entry:
    zh       - Chinese label shown in the node dropdown
    en       - English label
    prompt   - positive prompt fragment (visual description only)
    negative - style-specific negative fragment
    tags     - short metadata keywords
"""

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------

STYLES = {
    # --- 传统 / 民族 ---------------------------------------------------
    "tribal_totem": {
        "zh": "部落图腾",
        "en": "Tribal Totem",
        "prompt": (
            "bold tribal body painting, white clay and ochre lines crossing the skin, "
            "ritual totem patterns, hand-painted dots and stripes, indigenous ceremony aesthetics"
        ),
        "negative": "modern printed fabric, plastic sheen",
        "tags": "tribal, totem, white clay, ochre, ritual",
    },
    "aboriginal_dot": {
        "zh": "澳洲原住民点画",
        "en": "Aboriginal Dot Painting",
        "prompt": (
            "aboriginal-inspired dot body painting, concentric dot circles and songline pathways, "
            "earth pigment on skin, rhythm of small dots following the body's contours"
        ),
        "negative": "photographic texture, digital gradient",
        "tags": "aboriginal, dot painting, songline, earth pigment",
    },
    "african_ochre": {
        "zh": "非洲赭石纹",
        "en": "African Ochre",
        "prompt": (
            "african ceremonial body painting, red ochre and kaolin white brushwork, "
            "hand-drawn geometric scarification-inspired lines, warm matte pigment on dark skin"
        ),
        "negative": "glitter, neon colours",
        "tags": "african, ochre, kaolin, ceremonial",
    },
    "mehndi_henna": {
        "zh": "海娜纹样",
        "en": "Mehndi Henna",
        "prompt": (
            "mehndi-inspired body art, fine henna-brown filigree, paisley and vine tracery, "
            "delicate lace-like linework spreading over hands, arms and shoulders"
        ),
        "negative": "thick paint, airbrush gradient",
        "tags": "mehndi, henna, filigree, paisley",
    },
    "irezumi": {
        "zh": "日式刺青风格",
        "en": "Irezumi",
        "prompt": (
            "irezumi-inspired body painting, japanese tattoo motifs, koi fish, waves, chrysanthemum "
            "and wind bars, bold black outlines with red and indigo shading covering the back and arms"
        ),
        "negative": "pastel colours, childish style",
        "tags": "irezumi, japanese, koi, waves, chrysanthemum",
    },
    "chinese_ink": {
        "zh": "中国水墨",
        "en": "Chinese Ink Wash",
        "prompt": (
            "chinese ink-wash body painting, flowing xieyi brushwork in black ink, misty mountains "
            "and orchid strokes, calligraphic negative space, paper-white and grey tones on skin"
        ),
        "negative": "neon colours, plastic texture",
        "tags": "ink wash, xieyi, calligraphy, oriental",
    },
    "peking_opera": {
        "zh": "京剧脸谱",
        "en": "Peking Opera Mask",
        "prompt": (
            "peking opera face painting, bold symmetrical mask patterns, red and black lacquer-like "
            "blocks, gold accent lines around brows and eyes, theatrical costume aesthetics"
        ),
        "negative": "natural makeup, minimal paint",
        "tags": "peking opera, face paint, mask, theatre",
    },
    "blue_porcelain": {
        "zh": "青花瓷",
        "en": "Blue-and-White Porcelain",
        "prompt": (
            "blue-and-white porcelain body painting, cobalt blue underglaze floral scrolls and cloud "
            "patterns, crackle glaze texture, elegant chinese ceramic ornament on pale skin"
        ),
        "negative": "rainbow palette, graffiti",
        "tags": "porcelain, cobalt, ceramic, cloud pattern",
    },
    "art_nouveau": {
        "zh": "新艺术曲线",
        "en": "Art Nouveau",
        "prompt": (
            "art nouveau body painting, sinuous whiplash curves, gilded ornamental borders, "
            "stylised lilies and peacock feathers, mucha-inspired decorative linework"
        ),
        "negative": "brutalist, gritty texture",
        "tags": "art nouveau, mucha, ornamental, curves",
    },
    "stained_glass": {
        "zh": "彩绘玻璃",
        "en": "Stained Glass",
        "prompt": (
            "stained-glass body painting, saturated jewel-toned panes separated by heavy black lead "
            "lines, luminous rose window geometry wrapping the figure"
        ),
        "negative": "flat matte paint, pastel",
        "tags": "stained glass, lead lines, jewel tones",
    },

    # --- 自然 -----------------------------------------------------------
    "floral": {
        "zh": "花卉藤蔓",
        "en": "Floral Vine",
        "prompt": (
            "floral body painting, blooming peonies and roses with curling vines, layered petals "
            "following the body's curves, soft botanical illustration in full colour"
        ),
        "negative": "geometric abstraction, monochrome",
        "tags": "floral, peony, rose, botanical",
    },
    "botanical_mandala": {
        "zh": "植物曼陀罗",
        "en": "Botanical Mandala",
        "prompt": (
            "botanical mandala body painting, circular petal rosettes repeated across the skin, "
            "intricate leaf and seed motifs in radial symmetry"
        ),
        "negative": "asymmetric, messy",
        "tags": "mandala, botanical, radial symmetry",
    },
    "butterfly": {
        "zh": "蝴蝶蝶翼",
        "en": "Butterfly Wings",
        "prompt": (
            "butterfly body painting, iridescent wing patterns spreading from the shoulder blades, "
            "eyespots and veined wing membranes, morpho blue and orange scales"
        ),
        "negative": "flat colour, sticker look",
        "tags": "butterfly, wings, iridescent, morpho",
    },
    "feather_wings": {
        "zh": "羽毛羽翼",
        "en": "Feather Wings",
        "prompt": (
            "feather body painting, layered bird plumage in overlapping painted strokes, "
            "long primaries and soft downy coverts flowing across arms and back"
        ),
        "negative": "metal armour, neon",
        "tags": "feather, plumage, wings, bird",
    },
    "jungle_animal": {
        "zh": "兽纹皮毛",
        "en": "Animal Print",
        "prompt": (
            "animal-print body painting, tiger stripes and leopard rosettes adapted to the body's "
            "form, fur-like brush texture, big cat pattern in warm amber and black"
        ),
        "negative": "floral, geometric",
        "tags": "animal print, tiger, leopard, fur",
    },
    "ocean_wave": {
        "zh": "海洋波纹",
        "en": "Ocean Wave",
        "prompt": (
            "ocean body painting, crashing wave crests and foam curls in deep teal and ultramarine, "
            "fish scale shimmer, coral and kelp motifs along the ribs"
        ),
        "negative": "desert colours, dry texture",
        "tags": "ocean, wave, scales, coral",
    },
    "galaxy_cosmos": {
        "zh": "星空宇宙",
        "en": "Galaxy Cosmos",
        "prompt": (
            "galaxy body painting, nebula clouds in violet and magenta, dusted star fields, "
            "constellation lines and glowing planet rings across the skin"
        ),
        "negative": "daylight flat lighting, plain background",
        "tags": "galaxy, nebula, stars, cosmos",
    },
    "forest_camo": {
        "zh": "森林迷彩",
        "en": "Forest Camouflage",
        "prompt": (
            "forest camouflage body painting, moss green and bark brown dappled patches, "
            "leaf silhouettes and shadow gaps designed to blend the figure into foliage"
        ),
        "negative": "high contrast neon, spotlight",
        "tags": "camouflage, forest, dappled, blend",
    },
    "gold_leaf": {
        "zh": "金箔贴饰",
        "en": "Gold Leaf",
        "prompt": (
            "gold leaf body art, gilded flakes and brushed metallic gold covering shoulders and "
            "collarbones, kintsugi-like cracks of gold over matte skin"
        ),
        "negative": "cheap glitter, plastic gold",
        "tags": "gold leaf, gilding, kintsugi, metallic",
    },

    # --- 现代 / 抽象 ----------------------------------------------------
    "optical_illusion": {
        "zh": "3D 视错觉",
        "en": "Optical Illusion",
        "prompt": (
            "optical illusion body painting, trompe-l'oeil shading that makes the skin appear cut "
            "open or hollow, painted zippers and shadow gaps, hyper-real 3d effect"
        ),
        "negative": "flat 2d drawing, visible brush outline",
        "tags": "illusion, trompe-loeil, 3d, shading",
    },
    "cubist": {
        "zh": "立体主义",
        "en": "Cubist",
        "prompt": (
            "cubist body painting, fragmented planes of ochre, slate blue and umber, "
            "geometric facets that break the body into angular shapes, picasso-inspired"
        ),
        "negative": "photorealistic, smooth gradient",
        "tags": "cubist, facets, planes, picasso",
    },
    "pop_art": {
        "zh": "波普艺术",
        "en": "Pop Art",
        "prompt": (
            "pop art body painting, ben-day dots, thick black outlines, primary red yellow and blue "
            "colour blocks, comic-book halftone on skin"
        ),
        "negative": "renaissance realism, muted palette",
        "tags": "pop art, ben-day dots, halftone, comic",
    },
    "graffiti": {
        "zh": "街头涂鸦",
        "en": "Graffiti",
        "prompt": (
            "graffiti body painting, spray-can tags and throw-up lettering, drip marks and stencil "
            "edges, saturated street-art colour on the torso"
        ),
        "negative": "fine porcelain detail, classical",
        "tags": "graffiti, spray paint, stencil, street art",
    },
    "surreal": {
        "zh": "超现实主义",
        "en": "Surrealist",
        "prompt": (
            "surrealist body painting, melting clocks and floating doors, dreamlike imagery painted "
            "across the torso, dali-inspired impossible landscapes on skin"
        ),
        "negative": "ordinary portrait, plain skin",
        "tags": "surreal, dreamlike, dali, impossible",
    },
    "abstract_geometric": {
        "zh": "抽象几何",
        "en": "Abstract Geometric",
        "prompt": (
            "abstract geometric body painting, hard-edged triangles and arcs in a limited palette, "
            "bauhaus-inspired composition mapped onto the body's planes"
        ),
        "negative": "organic floral, painterly blur",
        "tags": "geometric, bauhaus, hard-edge, abstract",
    },
    "mandala": {
        "zh": "曼陀罗",
        "en": "Mandala",
        "prompt": (
            "mandala body painting, concentric rings of intricate linework centred on the sternum, "
            "symmetrical petal and lotus layers, fine white and gold detail"
        ),
        "negative": "asymmetry, rough sketch",
        "tags": "mandala, concentric, lotus, symmetry",
    },
    "watercolor": {
        "zh": "水彩晕染",
        "en": "Watercolour Wash",
        "prompt": (
            "watercolour body painting, translucent pigment blooms with soft bleeding edges, "
            "wet-on-wet gradients and pigment granulation, airy pastel washes on skin"
        ),
        "negative": "hard edges, opaque plastic paint",
        "tags": "watercolour, wash, bleed, translucent",
    },

    # --- 特效 / 潮流 ----------------------------------------------------
    "uv_blacklight": {
        "zh": "UV 荧光",
        "en": "UV Blacklight",
        "prompt": (
            "uv blacklight body painting, neon fluorescent lines glowing electric cyan and magenta "
            "under ultraviolet light, luminous paint on dark skin, glow-in-the-dark accents"
        ),
        "negative": "daylight, matte earth pigment",
        "tags": "uv, blacklight, fluorescent, glow",
    },
    "metallic_chrome": {
        "zh": "金属镜面",
        "en": "Metallic Chrome",
        "prompt": (
            "chrome body painting, liquid metal mirror finish on the skin, reflective silver "
            "highlights and sharp specular streaks, futuristic body sculpture"
        ),
        "negative": "matte pigment, watercolour",
        "tags": "chrome, mirror, liquid metal, reflective",
    },
    "biomechanical": {
        "zh": "仿生机械",
        "en": "Biomechanical",
        "prompt": (
            "biomechanical body painting, giger-inspired cables and pistons emerging from the skin, "
            "painted metal plating, hydraulic joints and glowing exhaust ports"
        ),
        "negative": "soft organic flowers, pastel",
        "tags": "biomechanical, giger, cybernetic, plating",
    },
    "cyberpunk": {
        "zh": "赛博朋克",
        "en": "Cyberpunk",
        "prompt": (
            "cyberpunk body painting, circuit-board tracery and neon signage, magenta and cyan "
            "rim-lit panels, glitch blocks and barcode marks along the arms"
        ),
        "negative": "rustic, vintage",
        "tags": "cyberpunk, neon, circuitry, glitch",
    },
    "sfx_wound": {
        "zh": "特效伤痕",
        "en": "SFX Wound",
        "prompt": (
            "special-effects body painting, painted fake lacerations and stitched gashes, "
            "bruise colour gradients in purple and green, realistic sfx makeup detail"
        ),
        "negative": "cartoon style, clean skin",
        "tags": "sfx, wound, makeup, gore effect",
    },
    "skeleton": {
        "zh": "骨骼骷髅",
        "en": "Skeleton",
        "prompt": (
            "skeleton body painting, painted bone structure over the skin, ribcage and vertebrae in "
            "ivory white with grey shading, hollow eye sockets and joint lines"
        ),
        "negative": "warm living skin, floral",
        "tags": "skeleton, bone, halloween, anatomy",
    },
    "painted_clothing": {
        "zh": "服装错觉",
        "en": "Painted Clothing",
        "prompt": (
            "painted clothing illusion, denim jacket and trousers airbrushed directly onto the skin, "
            "visible seams, buttons and fabric weave rendered as body paint"
        ),
        "negative": "real fabric, loose clothing",
        "tags": "painted clothing, denim, seams, illusion",
    },
    "glitter": {
        "zh": "闪粉亮片",
        "en": "Glitter",
        "prompt": (
            "glitter body art, dense iridescent sequins and holographic flakes, "
            "sparkling metallic confetti pattern catching the light across shoulders and chest"
        ),
        "negative": "matte, flat pigment",
        "tags": "glitter, sequins, holographic, sparkle",
    },

    # --- 国风 · 道教（来源：国风人体彩绘标签库） --------------------------
    "chinese_landscape": {
        "zh": "国风青绿山水",
        "en": "Chinese Blue-Green Landscape",
        "prompt": (
            "blue-green landscape body painting after classical Chinese scrolls, "
            "layered mineral-green mountains and azurite distant peaks flowing down the back, "
            "mist bands between the ridges, tiny pines, waterfalls and pavilions, "
            "fine ink outlines laid over the colour wash, bare skin kept as negative space"
        ),
        "negative": "neon colours, fluorescent cyan, japanese ukiyo-e wave, western oil landscape",
        "tags": "guofeng, blue-green landscape, mineral pigment, scroll",
    },
    "taiji_yinyang": {
        "zh": "太极阴阳鱼",
        "en": "Taiji Yin-Yang",
        "prompt": (
            "taiji yin-yang body painting, a symmetric black-and-white taiji wheel centred on the spine, "
            "two curved fish-shaped halves flowing with the muscle, ink black against paper white, "
            "crisp circular contour, bare skin left around the symbol"
        ),
        "negative": "asymmetric swirl, random spiral, neon colours, distorted circle",
        "tags": "taiji, yin-yang, symmetry, spine axis",
    },
    "bagua_trigram": {
        "zh": "八卦卦爻",
        "en": "Bagua Trigrams",
        "prompt": (
            "bagua body painting, eight trigrams ringed around the shoulder blades with a small taiji at the spine, "
            "straight broken and unbroken lines drawn with a fine liner, ink black over a pale mineral wash, "
            "orderly rhythmic spacing"
        ),
        "negative": "wrong trigram lines, extra trigrams, garbled symbols, japanese onmyoji talisman, neon colours",
        "tags": "bagua, trigram, ring layout, scapulae",
    },
    "four_symbols": {
        "zh": "四象神兽",
        "en": "Four Symbols",
        "prompt": (
            "four symbols body painting, azure dragon coiling over the left shoulder and arm, "
            "white tiger on the right, vermilion bird descending on the chest, "
            "black tortoise with its serpent wrapped around the waist, "
            "mineral pigment with fine ink outlines, classical Chinese mythology"
        ),
        "negative": "western dragon with bat wings, buddhist lion, japanese koi, neon colours",
        "tags": "four symbols, dragon, tiger, bird, tortoise",
    },
    "lunar_mansions": {
        "zh": "二十八星宿",
        "en": "Twenty-Eight Lunar Mansions",
        "prompt": (
            "twenty-eight lunar mansions body painting, a vertical star chart running along the spine, "
            "each constellation drawn as fine dots joined by thin ink lines, faint silver star dust, "
            "deep indigo wash fading into bare skin at the edges"
        ),
        "negative": "random dots, western zodiac wheel, neon stars, galaxy nebula photo",
        "tags": "lunar mansions, star chart, spine, indigo",
    },
    "taoist_talisman": {
        "zh": "道教符箓云篆",
        "en": "Taoist Talisman Script",
        "prompt": (
            "taoist talisman body painting, cloud-seal script strokes running vertically down the inner arm, "
            "cinnabar red and ink black, abstract seal-script structure without readable words, "
            "aged yellow-paper tone at the borders"
        ),
        "negative": "readable text, garbled characters, japanese ofuda, buddhist sutra, neon colours",
        "tags": "talisman, cloud-seal, cinnabar, inner arm",
    },
    "eight_immortals_treasures": {
        "zh": "暗八仙法器",
        "en": "Eight Immortals' Treasures",
        "prompt": (
            "eight immortals' treasures body painting, sword, palm-leaf fan, gourd, jade tablet, "
            "flower basket, fish drum, flute and lotus scattered along the ribs and waist line, "
            "each object drawn in fine ink line with muted mineral colour, ruyi clouds filling the gaps"
        ),
        "negative": "cartoon props, plastic sheen, readable text, neon colours",
        "tags": "eight immortals, treasures, ribs, waist line",
    },
    "chaoyuan_scroll": {
        "zh": "朝元仙仗长卷",
        "en": "Chaoyuan Procession Scroll",
        "prompt": (
            "grand chaoyuan procession body painting across the full back, "
            "taoist deities in imperial robes arranged in two rows flanking the spine as central axis, "
            "canopy banners and auspicious clouds between them, mineral azurite, malachite and cinnabar, "
            "fine ink linework in the manner of a Yuan-dynasty mural"
        ),
        "negative": "buddhist bodhisattva, japanese shrine, western angels, distorted faces, neon colours",
        "tags": "chaoyuan, procession, full back, mural",
    },
    "auspicious_beasts": {
        "zh": "仙鹤凤凰瑞兽",
        "en": "Auspicious Beasts",
        "prompt": (
            "auspicious beast body painting, a pair of red-crowned cranes with spread wings across both scapulae, "
            "a phoenix with trailing tail feathers down the back, a white deer at the waist, "
            "fine feather linework with mineral colour and matte gold wing edges"
        ),
        "negative": "western eagle, peacock, cartoon bird, neon colours",
        "tags": "crane, phoenix, deer, scapulae, feathers",
    },
    "interlocking_lotus": {
        "zh": "缠枝莲宝相花",
        "en": "Interlocking Lotus Scroll",
        "prompt": (
            "interlocking lotus scroll body painting, continuous baoxiang flower medallions linked by curling vine tendrils, "
            "wrapping the arm or torso, layered mineral pigment inside fine ink outlines, "
            "rhythmic repeating pattern that follows the limb"
        ),
        "negative": "random floral print, wallpaper pattern, neon colours, plastic sheen",
        "tags": "lotus scroll, baoxiang, continuous pattern, vine",
    },
    "wave_cliff_border": {
        "zh": "海水江崖纹",
        "en": "Wave and Cliff Border",
        "prompt": (
            "wave-and-cliff border body painting along the waist and hip line, "
            "layered stylised sea waves with standing rocks, azurite and malachite bands edged with gold line, "
            "fine ink outlines, classical Chinese court textile motif"
        ),
        "negative": "japanese great wave, realistic ocean photo, neon colours",
        "tags": "wave cliff, border, waist, court textile",
    },
    "ruyi_cloud": {
        "zh": "祥云如意纹",
        "en": "Ruyi Clouds",
        "prompt": (
            "ruyi cloud body painting, curling auspicious cloud scrolls drifting from the shoulder across the chest, "
            "soft mineral wash with fine ink outlines and matte gold edging, "
            "generous bare skin kept as negative space"
        ),
        "negative": "western cloud, cartoon cloud, heavy glitter, neon colours",
        "tags": "ruyi, auspicious cloud, shoulder, negative space",
    },
    "flying_apsara": {
        "zh": "飞天衣带",
        "en": "Flying Apsara Ribbons",
        "prompt": (
            "flying apsara body painting, a dunhuang-style celestial figure suggested only by flowing ribbons "
            "and trailing silk sashes along the shoulder blade and upper arm, "
            "mineral pigment with fine ink linework, the body's own movement completing the figure"
        ),
        "negative": "buddhist statue, angel wings, ballet costume, neon colours",
        "tags": "apsara, dunhuang, ribbons, shoulder",
    },
    "calligraphy_seal": {
        "zh": "书法题诗篆印",
        "en": "Calligraphy and Seal",
        "prompt": (
            "calligraphy body painting, vertical columns of running-script poetry brushed down the spine and rib side, "
            "a small cinnabar red seal stamp as the only accent, ink black on bare skin, "
            "wet-brush rhythm with dry-brush edges"
        ),
        "negative": "garbled characters, fake asian script, watermark text, japanese kanji tattoo",
        "tags": "calligraphy, seal, vertical text, ink",
    },
    "cloud_collar": {
        "zh": "云肩璎珞",
        "en": "Painted Cloud Collar",
        "prompt": (
            "painted cloud collar body painting, a four-lobed ruyi cloud collar drawn across both shoulders and the upper chest, "
            "beaded yingluo strands hanging from it, fine ink outlines with mineral colour and matte gold, "
            "the skin beneath left bare like silk"
        ),
        "negative": "real fabric garment, plastic jewellery, neon colours",
        "tags": "cloud collar, yingluo, shoulders, painted garment",
    },
    "immortal_isles": {
        "zh": "十洲三岛仙山",
        "en": "Immortal Isles",
        "prompt": (
            "immortal isles body painting, blue-green mountain peaks rising from a sea of clouds across the full back, "
            "tiny pavilions and cranes among the ridges, layered mineral pigment with ink outlines, "
            "the shoulder blades reading as mountain ridges"
        ),
        "negative": "japanese mount fuji, western fantasy castle, neon colours",
        "tags": "immortal isles, cloud sea, full back, peaks",
    },
    "heavenly_river": {
        "zh": "天河云水带",
        "en": "Heavenly River Ribbon",
        "prompt": (
            "heavenly river body painting, a ribbon of cloud-and-water motifs falling from the nape down the spine to the waist, "
            "silver white and pale azurite wash with fine ink curl lines, "
            "the pattern following the body's own axis"
        ),
        "negative": "random streak, tribal stripe, neon colours",
        "tags": "heavenly river, ribbon, spine, cloud water",
    },
    "huadian_forehead": {
        "zh": "花钿额饰",
        "en": "Huadian Forehead Mark",
        "prompt": (
            "huadian face painting, a small floral mark centred between the brows, "
            "fine cinnabar petals with matte gold tips, minimal coverage, "
            "natural skin left bare all around it"
        ),
        "negative": "full face paint, peking opera mask, cartoon sticker, neon colours",
        "tags": "huadian, forehead, face, cinnabar",
    },
    "koi_lotus": {
        "zh": "锦鲤莲塘",
        "en": "Koi and Lotus Pond",
        "prompt": (
            "koi and lotus body painting on the leg, a pair of koi swimming through lotus leaves and curling water lines, "
            "mineral cinnabar and malachite with ink outlines, "
            "each scale detailed with a fine liner"
        ),
        "negative": "japanese irezumi sleeve, cartoon fish, neon colours",
        "tags": "koi, lotus, leg, water",
    },
    "blend_background": {
        "zh": "人景合一彩绘",
        "en": "Camouflage Blend",
        "prompt": (
            "camouflage body painting blending the model into the backdrop, "
            "the painted pattern continuing seamlessly into the background surface, "
            "trompe-l'oeil silhouette aligned to the set, muted mineral palette, precise contour matching"
        ),
        "negative": "visible seam, mismatched colour, neon colours",
        "tags": "blend, camouflage, trompe-l'oeil, alignment",
    },
}


# ---------------------------------------------------------------------------
# Modifier vocabularies
# ---------------------------------------------------------------------------

PALETTES = {
    "natural_earth": ("大地色系", "earthy palette of ochre, clay red and charcoal"),
    "monochrome": ("黑白单色", "strict black and white monochrome palette"),
    "vivid_neon": ("高饱和霓虹", "vivid saturated neon palette of hot pink, lime and electric blue"),
    "pastel": ("粉彩马卡龙", "soft pastel palette of mint, peach and lavender"),
    "gold": ("金属金色", "rich metallic gold and bronze palette"),
    "silver": ("冰银冷调", "cool silver and ice-blue palette"),
    "chinese": ("国风青绿", "traditional chinese palette of mineral green, azurite and cinnabar"),
    "crimson": ("绯红", "dramatic crimson and deep burgundy palette"),
    "rainbow": ("彩虹渐变", "smooth rainbow gradient across the full spectrum"),
    "uv_neon": ("UV 霓虹", "uv-reactive fluorescent palette glowing under blacklight"),
    "jewel": ("宝石色", "jewel-toned palette of emerald, sapphire and amethyst"),
}

TECHNIQUES = {
    "brush": ("手绘笔触", "visible hand-painted brush strokes with expressive edges"),
    "sponge": ("海绵点涂", "stippled sponge texture with soft feathered edges"),
    "airbrush": ("喷枪渐变", "smooth airbrush gradients and flawless even coverage"),
    "stencil": ("模板漏印", "crisp stencil-cut shapes with hard sprayed edges"),
    "sfx_silicone": ("特效硅胶", "raised prosthetic sfx silicone texture"),
    "freehand": ("自由手绘", "loose freehand linework following the body's curves"),
}

LIGHTING = {
    "studio": ("影棚柔光", "soft studio lighting, seamless neutral backdrop"),
    "blacklight": ("黑光灯", "blacklight uv lighting in a dark room"),
    "natural": ("户外自然光", "natural daylight outdoors"),
    "stage": ("舞台戏剧光", "dramatic stage lighting with coloured gels"),
    "hard": ("强反差硬光", "hard directional light with deep contrast"),
    "golden": ("黄金时刻", "warm golden-hour sunlight"),
}

COVERAGE = {
    "face": ("面部", "body paint concentrated on the face and neck"),
    "upper_body": ("上半身", "body paint covering the torso, shoulders and arms"),
    "full_body": ("全身", "full-body paint, a continuous design wrapping the whole figure"),
}

QUALITY_POSITIVE = (
    "professional body-painting photography, painted skin texture, crisp linework, "
    "sharp focus, high detail, 8k"
)

QUALITY_NEGATIVE = (
    "blurry, low resolution, jpeg artifacts, watermark, text, signature, "
    "bad anatomy, deformed hands, extra fingers, fused limbs, "
    "plastic-looking paint, cracked paint, smudged paint, uneven coverage, "
    "duplicate pattern, obvious photoshop seams"
)

# 「写真」模式用的一套画质词与负向：不含 body-painting / painted skin 之类的彩绘指纹
PHOTO_QUALITY_POSITIVE = (
    "professional portrait photography, natural skin texture, crisp detail, sharp focus, 8k"
)

PHOTO_QUALITY_NEGATIVE = (
    "blurry, low resolution, jpeg artifacts, watermark, text, signature, "
    "bad anatomy, deformed hands, extra fingers, fused limbs, obvious photoshop seams"
)

# Appended only when the node's `artistic_guard` toggle is on. Keeps output
# leaning towards editorial body-art rather than adult content.
GUARD_NEGATIVE = (
    "explicit nudity, nsfw, sexualized pose, exposed genitals, lingerie, "
    "suggestive expression, bedroom setting"
)

STYLE_KEYS = list(STYLES.keys())

DETAIL_ADJECTIVES = [
    (1, "minimal, sparse body paint"),
    (3, "simple bold body paint"),
    (5, "detailed body painting"),
    (7, "intricate, highly detailed body painting"),
    (8, "very intricate body painting with fine linework"),
    (10, "extremely intricate hyper-detailed body painting, microscopic linework"),
]


def detail_phrase(level):
    """Map a 1-10 detail level to a leading phrase."""
    level = max(1, min(10, int(level)))
    phrase = DETAIL_ADJECTIVES[0][1]
    for threshold, text in DETAIL_ADJECTIVES:
        if level >= threshold:
            phrase = text
    return phrase


def style_prompt(key):
    return STYLES[key]["prompt"]


def style_negative(key):
    return STYLES[key]["negative"]

# ---------------------------------------------------------------------------
# 妆发扩展（选项取自 ComfyUI-Luori-Sunset 的 lr 库：整体妆容预设 / 底妆 /
# 眼影 / 发色模式 / 发色色调，这里改写成可直接进提示词的英文短语）
# 键 = 下拉里的中文标签，值 = 英文提示词片段；顺序就是下拉顺序。
# ---------------------------------------------------------------------------

MAKEUP_PRESETS = {
    "自然裸妆": "a light, barely-there makeup look with soft brows and muted nude lips",
    "清透裸粉妆": "a sheer base with soft pink blush and glossy nude-pink lips",
    "蜜桃珊瑚妆": "a light base with peachy blush and soft coral lips",
    "奶茶棕妆": "a soft-matte base with milk-tea brown eye makeup and muted milk-tea lips",
    "豆沙柔雾妆": "a fine soft-matte base with restrained eye makeup and muted bean-paste lips",
    "清透水光妆": "a sheer dewy base with softly shimmering eyes and glassy translucent lips",
    "明艳红唇妆": "a clean base with crisp eyeliner and a sharply defined bright red lip",
    "浆果色妆容": "a fine base with deep brown eye makeup and vivid berry lips",
    "大地色妆容": "low-saturation earthy makeup, warm and understated",
    "小烟熏妆": "a softly blended light smoky eye makeup",
    "伪素颜妆": "a sheer no-makeup makeup look",
}

MAKEUP_BASE = {
    "轻薄自然": "a thin, natural base that keeps the skin's real texture",
    "水润光泽": "a dewy finish with a soft sheen on the cheekbones and the centre of the face",
    "柔雾半哑光": "a soft semi-matte base with controlled shine and a faint glow left",
    "干净哑光": "a clean matte base with fine texture and very little reflection",
    "缎光底妆": "an even satin finish with soft light-to-shadow transitions",
    "清透提亮": "a sheer base with subtle brightening through the centre of the face and even tone",
    "暖调自然": "a warm-toned natural base with moderate coverage",
    "冷调清透": "a neutral-cool luminous base with a translucent surface",
    "商业精修底妆": "an evenly toned, clean-edged base that still keeps fine skin texture",
    "胶片自然底妆": "a lightly covering base that stays natural under film grain",
    "玻璃光泽": "a clear glassy gloss across the skin",
    "粉雾哑光": "a fine powdery matte finish",
}

EYESHADOWS = {
    "裸米色": "nude beige eyeshadow swept lightly over the lids",
    "柔桃色": "soft peach eyeshadow blended over the upper lid and outer lower lash line",
    "玫瑰棕": "low-saturation rose-brown eyeshadow in soft layers",
    "奶茶棕": "light milk-tea brown eyeshadow diffused out from the lash roots",
    "暖棕色": "warm brown eyeshadow deepening the outer corners and the crease",
    "冷灰褐": "cool taupe eyeshadow shaping a restrained crease",
    "珊瑚色": "sheer coral eyeshadow laid softly over the lids",
    "灰粉色": "low-saturation dusty pink eyeshadow blended around the eyes",
    "香槟细闪": "champagne shimmer concentrated on the centre of the upper lids",
    "金棕色": "a golden-brown sheen layered with deeper brown outer corners",
    "砖红色": "brick-red eyeshadow focused on the outer corner and the lower lash line",
    "梅子色": "deep plum eyeshadow at the outer corners for a tapered depth",
    "烟灰色": "smoky gray eyeshadow fading from the lash line up into the crease",
    "橄榄金": "low-saturation olive green overlaid with fine gold shimmer",
    "薰衣草紫": "soft lavender-purple eyeshadow",
    "薄荷绿": "sheer mint-green eyeshadow",
    "冷调银灰": "pearlescent cool silver-gray eyeshadow",
    "珠光白": "brightening pearl white eyeshadow",
}

# 发色模式是控制项：基础发色 = 不写色调；进阶染发 = 允许写「发色色调」
HAIR_MODES = ("基础发色", "进阶染发")

HAIR_UNDERTONES = {
    "自然中性色调": "a near-neutral, natural undertone",
    "温暖棕调": "a soft warm brown undertone",
    "红棕底调": "a clear but restrained red-brown undertone",
    "金色底调": "a bright, fine golden undertone",
    "蜂蜜暖调": "a honey-warm undertone between gold and light brown",
    "铜色底调": "a copper-red undertone with a metallic sheen",
    "灰调": "a low-saturation cool ash undertone",
    "蓝黑反光": "a deep blue-black sheen visible only in the highlights",
    "酒红底调": "a deep burgundy undertone",
    "米金底调": "a soft, low-saturation beige-gold undertone",
    "珍珠冷光": "a pearl sheen alternating silver white and pale gray",
    "玫瑰粉调": "a soft, low-saturation rosy-pink undertone",
    "烟熏色调": "a smoky gray tone of lowered lightness",
    "轻微虹彩": "a subtle cool-warm iridescence that shifts with the angle",
    "灰蓝底调": "a cool ash-blue undertone",
    "紫灰底调": "a soft lavender-gray undertone",
    "薄荷底调": "a clear mint-green undertone",
    "银灰光泽": "a metallic silver-gray sheen",
}
