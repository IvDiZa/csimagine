# 🎨 DESIGN SYSTEM REFERENCE

## Color Palette - 90's Pastel Pink Vibe

### PRIMARY COLORS
```
🔴 Pixel Hot Pink:     #FF69B4  (Buttons, highlights)
💗 Pixel Light Pink:   #FFD9E8  (Hover states)
🌸 Pixel Pale Pink:    #FFE8F3  (Backgrounds)
```

### SECONDARY COLORS
```
💜 Pixel Lavender:     #E6D5F0  (Accents)
✨ Pixel Peach:        #FFCDB2  (Warm highlights)
🍼 Pixel Cream:        #FFFAF0  (Light backgrounds)
```

### NEUTRAL COLORS
```
🖤 Pixel Dark:         #3D2645  (Text, borders)
🧠 Pixel Gray:         #8B7B8B  (Muted text)
```

### SPECIAL EFFECTS
```
✨ Neon Glow:          rgba(255, 105, 180, 0.6)
🔆 8-bit Shadow:       0 4px 0 #3D2645
💫 CRT Scanlines:      Animated overlay
```

---

## FONT FAMILIES

### Display Font (Pixel Art)
```css
font-family: 'Press Start 2P', cursive;
/* Used for: Headers, titles, brand name */
/* Sizes: 1rem - 1.2rem (small due to pixel density) */
```

### Body Font (Readable)
```css
font-family: 'Comic Neue', 'Arial', sans-serif;
/* Used for: Body text, buttons, inputs */
/* Sizes: 0.75rem - 1rem */
```

---

## COMPONENT STYLES

### Buttons
```css
/* STYLE */
border: 3px solid #3D2645;
border-radius: 0;  /* No rounding - pixelated look */
padding: 10px 16px;
background: #FF69B4;
color: white;
box-shadow: 0 4px 0 #3D2645;
font-weight: bold;
text-transform: uppercase;

/* HOVER */
transform: translate(2px, -2px);
box-shadow: 2px 2px 0 #3D2645, 0 0 10px rgba(255, 105, 180, 0.6);
```

### Cards
```css
border: 4px solid #3D2645;
background: white;
box-shadow: 0 4px 0 #3D2645;
border-radius: 0;

/* HOVER */
transform: translate(-2px, -4px);
box-shadow: 4px 8px 0 rgba(61, 38, 69, 0.3);
```

### Input Fields
```css
border: 2px solid #3D2645;
background: #FFFAF0;
padding: 10px;
border-radius: 0;
box-shadow: 2px 2px 0 rgba(61, 38, 69, 0.2);

/* FOCUS */
outline: none;
background: white;
box-shadow: 0 4px 0 #3D2645, 0 0 10px rgba(255, 105, 180, 0.6);
```

### Modal Dialog
```css
border: 6px solid #3D2645;
background: white;
padding: 25px;
box-shadow: 0 4px 0 #3D2645;
animation: popIn 0.3s cubic-bezier(0.68, -0.55, 0.265, 1.55);
```

---

## ANIMATIONS

### Float Up (Pixel Magic Effect)
```css
@keyframes floatUpPixel {
  0% { 
    transform: translateY(0) scale(0.7);
    opacity: 1;
  }
  50% { opacity: 1; }
  100% { 
    transform: translateY(-150px) scale(1.2);
    opacity: 0;
  }
}
/* Duration: 1.5s */
/* Easing: cubic-bezier(0.25, 0.46, 0.45, 0.94) */
```

### Pop In (Modal)
```css
@keyframes popIn {
  0% { 
    transform: scale(0.8);
    opacity: 0;
  }
  100% { 
    transform: scale(1);
    opacity: 1;
  }
}
/* Duration: 0.3s */
/* Easing: cubic-bezier(0.68, -0.55, 0.265, 1.55) */
```

### CRT Scanlines
```css
@keyframes scanlines {
  0% { transform: translateY(0); }
  100% { transform: translateY(2px); }
}
/* Duration: 0.1s linear infinite */
```

### Fade Out (Toast)
```css
@keyframes fadeOut {
  0% { opacity: 1; }
  70% { opacity: 1; }
  100% { opacity: 0; visibility: hidden; }
}
/* Duration: 3s */
```

---

## SPACING SYSTEM

```
Base Unit: 4px

✓ xs: 4px   (margins, small gaps)
✓ sm: 8px   (small padding)
✓ md: 12px  (standard padding)
✓ lg: 16px  (section padding)
✓ xl: 20px  (large sections)
✓ 2xl: 40px (major sections)
```

---

## SHADOW SYSTEM

```css
/* 8-bit Drop Shadow (Retro) */
box-shadow: 0 4px 0 #3D2645;

/* Neon Glow (Hover) */
box-shadow: 0 0 10px rgba(255, 105, 180, 0.6);

/* Combined */
box-shadow: 0 4px 0 #3D2645, 0 0 10px rgba(255, 105, 180, 0.6);

/* Offset (On hover) */
box-shadow: 2px 2px 0 #3D2645, 0 0 10px rgba(255, 105, 180, 0.6);
```

---

## RESPONSIVE BREAKPOINTS

```css
/* Desktop (Default) */
/* Full layout with all features */

/* Tablet (max-width: 768px) */
.camera-container { flex-direction: column; }
.video-panel { max-width: 400px; }
.fab { width: 60px; height: 60px; }

/* Mobile (max-width: 480px) */
nav { flex-direction: column; }
.masonry-container { grid-template-columns: 1fr; }
.btn { font-size: 0.7rem; }
```

---

## ICON STYLING

### Font Awesome Icons
```css
/* Standard */
<i class="fas fa-heart" style="color:#FF69B4;"></i>

/* With Shadow */
filter: drop-shadow(0 0 2px rgba(255, 105, 180, 0.8));

/* Colored Meme Effects */
<i class="fas fa-fan" style="color:#ffaa44;"></i>      /* Rasengan - Orange */
<i class="fas fa-dragon" style="color:#ff6644;"></i>  /* Dragon - Red */
<i class="fas fa-fire" style="color:#ff8844;"></i>    /* Fire - Orange-Red */
<i class="fas fa-skull" style="color:#aa88aa;"></i>   /* Skull - Purple */
<i class="fas fa-star" style="color:#ffcc88;"></i>    /* Star - Yellow */
```

---

## TEXT STYLES

### Headings
```css
font-family: 'Press Start 2P';
font-size: 1rem - 1.2rem;
color: #3D2645;
text-transform: uppercase;
letter-spacing: 2px;
text-shadow: 2px 2px 0 rgba(255, 179, 217, 0.5);
```

### Body Text
```css
font-family: 'Comic Neue', sans-serif;
font-size: 0.85rem - 0.95rem;
color: #3D2645;
line-height: 1.4;
```

### Labels
```css
font-size: 0.8rem - 0.9rem;
font-weight: bold;
color: #3D2645;
text-transform: uppercase;
```

---

## EFFECT ICONS

```javascript
// Hearts: Pink floating hearts
💗 #FF69B4 / #FFD9E8

// Sparkles: Yellow/gold stars
✨ #FFCC88 / #FFD966

// Clone: Ghost + leaves
👻 #B38B6D (ghost)
🍃 #8FBC6E (leaf)

// Memes: Various colors
- Rasengan: Orange (#FFAA44)
- Dragon: Red (#FF6644)
- Fire: Orange-Red (#FF8844)
- Skull: Purple (#AA88AA)
- Smile: Yellow (#FFDD44)
- Star: Gold (#FFCC88)
```

---

## ACCESSIBILITY

✅ **High Contrast**: Dark text on light backgrounds
✅ **Font Sizes**: Readable at 0.85rem minimum
✅ **Button Size**: 56x56px minimum (FAB)
✅ **Colors**: No red/green only distinction
✅ **Touch Targets**: 48x48px minimum
✅ **Alt Text**: Images have descriptions
✅ **ARIA Labels**: Buttons have titles

---

## LOADING INDICATORS

### Toast Notification
```
Position: Top right
Duration: 3 seconds
Background: #3D2645
Color: White
Border: 3px solid #FF69B4
Padding: 12px 20px
Animation: Slide in from right
```

### Floating Icons
```
Duration: 1.2 seconds
Start: User position
End: 150px up
Animation: Scale + fade
Size: 2rem
```

---

## PERFORMANCE TIPS

✓ CRT scanlines animation uses `linear` for smoothness
✓ Floating icons removed after animation completes
✓ Canvas clears every frame for hand tracking
✓ WebSocket broadcasts on hand movement
✓ Images stored as base64 in posts
✓ Lazy loading for masonry grid

---

## CUSTOM CSS CLASSES

```css
.pixel-pink      /* #FF69B4 background */
.pixel-dark      /* #3D2645 text */
.btn             /* Standard button */
.btn-secondary   /* Lavender button */
.floating-icon   /* Animation container */
.post-card       /* Grid card style */
.learn-card      /* Learning material card */
.modal           /* Dialog box */
.toast           /* Notification */
.filter-chip     /* Tag/filter button */
```

---

## FUTURE CUSTOMIZATION

To customize colors, edit `:root` variables in `style.css`:

```css
:root {
  --pixel-hot-pink: #FF69B4;     /* Change primary color */
  --pixel-dark: #3D2645;          /* Change text/border */
  --font-pixel: 'Press Start 2P';  /* Change display font */
}
```

---

*Design System Version: 1.0*
*Theme: 90's Pastel Pixel Vibe*
*Last Updated: April 17, 2026*
