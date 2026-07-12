import json
from models.state import State

def generate_html_presentation(state: State) -> str:
    """
    Generates a standalone, self-contained HTML slideshow file based on the state's presentation.
    """
    slides_list = [
        {
            "title": s.title,
            "content": s.content,
            "speaker_notes": s.speaker_notes,
            "layout": s.layout
        }
        for s in state.presentation
    ]
    slides_json = json.dumps(slides_list)
    
    html = f"""<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Presentation: {state.query}</title>
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Outfit Font -->
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700;800&display=swap" rel="stylesheet">
    <!-- Material Symbols -->
    <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200" rel="stylesheet" />
    <style>
        body {{
            font-family: 'Outfit', sans-serif;
            background-color: #0A0A0A;
            color: #e5e2e1;
            overflow: hidden;
            user-select: none;
        }}
        .glass-card {{
            background: rgba(18, 18, 18, 0.7);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.05);
        }}
        .teal-glow {{
            box-shadow: 0 0 40px rgba(45, 212, 191, 0.15);
        }}
        .slide-transition {{
            transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
        }}
    </style>
</head>
<body class="w-screen h-screen flex flex-col justify-between p-8 relative">
    <!-- Background Atmospheric Effect -->
    <div class="fixed inset-0 -z-10 overflow-hidden pointer-events-none">
        <div class="absolute top-[10%] left-[10%] w-[600px] h-[600px] bg-teal-500/5 rounded-full blur-[150px]"></div>
        <div class="absolute bottom-[10%] right-[10%] w-[500px] h-[500px] bg-emerald-500/5 rounded-full blur-[130px]"></div>
    </div>

    <!-- Header / Progress Bar -->
    <header class="flex items-center justify-between z-10">
        <div class="flex items-center gap-4">
            <span class="font-bold text-xl tracking-tight text-teal-400">Investigo</span>
            <span class="text-xs text-slate-500">|</span>
            <span class="text-xs text-slate-400 max-w-xs truncate">{state.query}</span>
        </div>
        <div class="flex items-center gap-4">
            <button onclick="toggleSpeakerNotes()" class="p-2 rounded-full hover:bg-white/5 text-slate-400 hover:text-white transition-colors" title="Toggle Speaker Notes">
                <span class="material-symbols-outlined">description</span>
            </button>
            <button onclick="toggleFullscreen()" class="p-2 rounded-full hover:bg-white/5 text-slate-400 hover:text-white transition-colors" title="Toggle Fullscreen">
                <span class="material-symbols-outlined" id="fs-icon">fullscreen</span>
            </button>
        </div>
    </header>

    <!-- Slide Canvas -->
    <main class="flex-1 flex items-center justify-center my-6 relative overflow-hidden" id="slide-container">
        <!-- Slides will dynamically inject here -->
    </main>

    <!-- Bottom Controls & Speaker Notes Drawer -->
    <footer class="flex flex-col gap-4 z-10">
        <!-- Speaker Notes Box (Collapsible) -->
        <div id="notes-drawer" class="hidden glass-card rounded-2xl p-6 border-teal-500/10 text-sm max-w-3xl mx-auto w-full transition-all duration-300">
            <div class="flex items-center gap-2 mb-2 text-xs font-semibold text-teal-400 uppercase tracking-wider">
                <span class="material-symbols-outlined text-sm">campaign</span>
                <span>Presenter Notes</span>
            </div>
            <p id="speaker-notes-text" class="text-slate-300 italic leading-relaxed">
                Presenter notes go here...
            </p>
        </div>

        <div class="flex items-center justify-between">
            <!-- Progress text -->
            <div class="text-xs text-slate-400 font-medium">
                Slide <span id="current-slide-num" class="text-teal-400 font-bold">1</span> of <span id="total-slides-num font-bold">1</span>
            </div>
            
            <!-- Controls -->
            <div class="flex items-center gap-3">
                <button onclick="prevSlide()" class="p-3 rounded-full bg-white/5 border border-white/10 hover:border-teal-400/30 text-white active:scale-95 transition-all disabled:opacity-30 disabled:scale-100" id="prev-btn">
                    <span class="material-symbols-outlined block text-sm">chevron_left</span>
                </button>
                <button onclick="nextSlide()" class="p-3 rounded-full bg-white/5 border border-white/10 hover:border-teal-400/30 text-white active:scale-95 transition-all disabled:opacity-30 disabled:scale-100" id="next-btn">
                    <span class="material-symbols-outlined block text-sm">chevron_right</span>
                </button>
            </div>
        </div>

        <!-- Slider Bar -->
        <div class="w-full h-1 bg-white/5 rounded-full overflow-hidden">
            <div id="progress-bar" class="h-full bg-gradient-to-r from-teal-400 to-emerald-400 transition-all duration-300" style="width: 0%"></div>
        </div>
    </footer>

    <script>
        const slides = {slides_json};
        let currentSlide = 0;
        let showNotes = false;

        function renderSlide() {{
            const container = document.getElementById('slide-container');
            const data = slides[currentSlide];
            
            if (!data) return;

            // Update footer
            document.getElementById('current-slide-num').innerText = currentSlide + 1;
            document.getElementById('total-slides-num font-bold').innerText = slides.length;
            document.getElementById('progress-bar').style.width = `${{((currentSlide + 1) / slides.length) * 100}}%`;
            
            // Set speaker notes
            document.getElementById('speaker-notes-text').innerText = data.speaker_notes || "No notes for this slide.";
            
            // Update buttons disabled status
            document.getElementById('prev-btn').disabled = (currentSlide === 0);
            document.getElementById('next-btn').disabled = (currentSlide === slides.length - 1);

            // Construct Slide HTML depending on Layout
            let contentHtml = '';
            const layout = data.layout.toLowerCase();

            if (layout === 'title') {{
                contentHtml = `
                    <div class="text-center max-w-4xl px-8 slide-transition opacity-0 scale-95 transform duration-500" id="slide-inner">
                        <div class="w-24 h-1 bg-teal-400 mx-auto mb-8 rounded-full shadow-[0_0_10px_rgba(45,212,191,0.5)]"></div>
                        <h1 class="text-5xl md:text-6xl font-bold tracking-tight text-white mb-6 leading-tight">
                            ${{data.title}}
                        </h1>
                        <p class="text-xl md:text-2xl text-slate-400 font-light leading-relaxed max-w-2xl mx-auto">
                            ${{data.content.join(' • ')}}
                        </p>
                    </div>
                `;
            }} else if (layout === 'conclusion') {{
                contentHtml = `
                    <div class="glass-card rounded-3xl p-10 md:p-16 max-w-3xl w-full text-center border-teal-500/10 teal-glow slide-transition opacity-0 scale-95 transform duration-500" id="slide-inner">
                        <span class="material-symbols-outlined text-teal-400 text-5xl mb-4 animate-pulse">check_circle</span>
                        <h2 class="text-3xl md:text-4xl font-bold text-white mb-6">${{data.title}}</h2>
                        <div class="space-y-4 max-w-lg mx-auto">
                            ${{data.content.map(bullet => `<p class="text-lg text-slate-300 leading-relaxed">${{bullet}}</p>`).join('')}}
                        </div>
                    </div>
                `;
            }} else if (layout === 'split') {{
                const mid = Math.ceil(data.content.length / 2);
                const col1 = data.content.slice(0, mid);
                const col2 = data.content.slice(mid);
                contentHtml = `
                    <div class="w-full max-w-5xl px-8 slide-transition opacity-0 scale-95 transform duration-500" id="slide-inner">
                        <h2 class="text-3xl font-bold text-teal-400 mb-8 border-b border-white/5 pb-4">${{data.title}}</h2>
                        <div class="grid grid-cols-1 md:grid-cols-2 gap-10">
                            <div class="space-y-4">
                                ${{col1.map(bullet => `
                                    <div class="flex items-start gap-4">
                                        <span class="material-symbols-outlined text-teal-400 mt-1 text-base">arrow_right_alt</span>
                                        <p class="text-lg text-slate-300 leading-relaxed">${{bullet}}</p>
                                    </div>
                                `).join('')}}
                            </div>
                            <div class="space-y-4">
                                ${{col2.map(bullet => `
                                    <div class="flex items-start gap-4">
                                        <span class="material-symbols-outlined text-teal-400 mt-1 text-base">arrow_right_alt</span>
                                        <p class="text-lg text-slate-300 leading-relaxed">${{bullet}}</p>
                                    </div>
                                `).join('')}}
                            </div>
                        </div>
                    </div>
                `;
            }} else if (layout === 'highlights') {{
                contentHtml = `
                    <div class="w-full max-w-6xl px-8 slide-transition opacity-0 scale-95 transform duration-500" id="slide-inner">
                        <h2 class="text-3xl font-bold text-teal-400 mb-10 border-b border-white/5 pb-4">${{data.title}}</h2>
                        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                            ${{data.content.map(bullet => {{
                                const words = bullet.split(' ');
                                const head = words.slice(0, 3).join(' ') + '...';
                                return `
                                    <div class="glass-card rounded-2xl p-6 border-teal-500/10 hover:border-teal-400/20 hover:-translate-y-1 transition-all duration-300">
                                        <div class="w-8 h-8 rounded-lg bg-teal-400/10 flex items-center justify-center text-teal-400 mb-4 font-bold text-sm">
                                            <span class="material-symbols-outlined text-sm">star</span>
                                        </div>
                                        <h3 class="text-lg font-semibold text-white mb-2">${{head}}</h3>
                                        <p class="text-sm text-slate-400 leading-relaxed">${{bullet}}</p>
                                    </div>
                                `;
                            }}).join('')}}
                        </div>
                    </div>
                `;
            }} else {{
                // Default content
                contentHtml = `
                    <div class="w-full max-w-4xl px-8 slide-transition opacity-0 scale-95 transform duration-500" id="slide-inner">
                        <h2 class="text-3xl font-bold text-teal-400 mb-8 border-b border-white/5 pb-4">${{data.title}}</h2>
                        <div class="space-y-6">
                            ${{data.content.map(bullet => `
                                <div class="flex items-start gap-4">
                                    <span class="material-symbols-outlined text-teal-400 mt-1 text-lg">radio_button_checked</span>
                                    <p class="text-xl text-slate-300 leading-relaxed">${{bullet}}</p>
                                </div>
                            `).join('')}}
                        </div>
                    </div>
                `;
            }}

            container.innerHTML = contentHtml;
            
            // Trigger animation
            setTimeout(() => {{
                const inner = document.getElementById('slide-inner');
                if (inner) {{
                    inner.classList.remove('opacity-0', 'scale-95');
                    inner.classList.add('opacity-100', 'scale-100');
                }}
            }}, 50);
        }}

        function nextSlide() {{
            if (currentSlide < slides.length - 1) {{
                currentSlide++;
                renderSlide();
            }}
        }}

        function prevSlide() {{
            if (currentSlide > 0) {{
                currentSlide--;
                renderSlide();
            }}
        }}

        function toggleSpeakerNotes() {{
            showNotes = !showNotes;
            const drawer = document.getElementById('notes-drawer');
            if (showNotes) {{
                drawer.classList.remove('hidden');
            }} else {{
                drawer.classList.add('hidden');
            }}
        }}

        function toggleFullscreen() {{
            if (!document.fullscreenElement) {{
                document.documentElement.requestFullscreen().then(() => {{
                    document.getElementById('fs-icon').innerText = 'fullscreen_exit';
                }}).catch(err => {{
                    console.error(`Error attempting to enable fullscreen: ${{err.message}}`);
                }});
            }} else {{
                document.exitFullscreen().then(() => {{
                    document.getElementById('fs-icon').innerText = 'fullscreen';
                }});
            }}
        }}

        // Key bindings
        document.addEventListener('keydown', (e) => {{
            if (e.key === 'ArrowRight' || e.key === 'Space') {{
                nextSlide();
            }} else if (e.key === 'ArrowLeft') {{
                prevSlide();
            }} else if (e.key === 'f') {{
                toggleFullscreen();
            }} else if (e.key === 's') {{
                toggleSpeakerNotes();
            }}
        }});

        // Swipe support
        let startX = 0;
        document.addEventListener('touchstart', e => {{
            startX = e.changedTouches[0].screenX;
        }});
        document.addEventListener('touchend', e => {{
            let endX = e.changedTouches[0].screenX;
            if (startX - endX > 50) nextSlide();
            if (endX - startX > 50) prevSlide();
        }});

        // Init
        renderSlide();
    </script>
</body>
</html>"""
    return html
