document.addEventListener('DOMContentLoaded', () => {
    // UI Elements
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('pdfUpload');
    const fileNameDisplay = document.getElementById('fileName');
    const rawTextInput = document.getElementById('rawTextInput');
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    const analyzeBtn = document.getElementById('analyzeBtn');
    const analyzeBtnText = document.getElementById('analyzeBtnText');
    const analyzeBtnIcon = document.getElementById('analyzeBtnIcon');
    const analyzeBtnLoader = document.getElementById('analyzeBtnLoader');
    const analyzeStatus = document.getElementById('analyzeStatus');

    const documentTypeRadios = document.querySelectorAll('input[name="documentType"]');
    const singleChapterInputArea = document.getElementById('singleChapterInputArea');
    const hintCard = document.getElementById('hintCard');

    const inputArea = document.getElementById('inputArea');
    const chapterArea = document.getElementById('chapterArea');
    const chapterGrid = document.getElementById('chapterGrid');
    const backToInputBtn = document.getElementById('backToInputBtn');
    
    const resultArea = document.getElementById('resultArea');
    const documentContent = document.getElementById('documentContent');
    const resultChapterTitle = document.getElementById('resultChapterTitle');
    const backToChaptersBtn = document.getElementById('backToChaptersBtn');
    const downloadBtn = document.getElementById('downloadBtn');

    // Steppers
    const step1 = document.getElementById('step1');
    const step2 = document.getElementById('step2');
    const step3 = document.getElementById('step3');

    // State
    let selectedFile = null;
    let chaptersData = [];
    let currentInputMode = 'uploadTab';

    // Tabs Logic
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            btn.classList.add('active');
            const target = btn.getAttribute('data-target');
            document.getElementById(target).classList.add('active');
            currentInputMode = target;
            checkInputReady();
        });
    });

    rawTextInput.addEventListener('input', checkInputReady);

    documentTypeRadios.forEach(radio => {
        radio.addEventListener('change', (e) => {
            if (e.target.value === 'single_chapter') {
                singleChapterInputArea.classList.remove('hidden');
                hintCard.classList.add('hidden');
            } else {
                singleChapterInputArea.classList.add('hidden');
                hintCard.classList.remove('hidden');
            }
        });
    });

    // Drag and Drop logic
    dropZone.addEventListener('dragover', (e) => { e.preventDefault(); dropZone.classList.add('dragover'); });
    dropZone.addEventListener('dragleave', () => { dropZone.classList.remove('dragover'); });
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault(); dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length) handleFileSelect(e.dataTransfer.files[0]);
    });
    dropZone.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) handleFileSelect(e.target.files[0]);
    });

    function handleFileSelect(file) {
        if (file.type !== 'application/pdf') {
            alert('Please select a valid PDF file.'); return;
        }
        selectedFile = file;
        fileNameDisplay.textContent = `File Ready: ${file.name}`;
        fileNameDisplay.classList.remove('hidden');
        checkInputReady();
    }

    function checkInputReady() {
        if (currentInputMode === 'uploadTab' && selectedFile) {
            analyzeBtn.disabled = false;
        } else if (currentInputMode === 'pasteTab' && rawTextInput.value.trim().length > 10) {
            analyzeBtn.disabled = false;
        } else {
            analyzeBtn.disabled = true;
        }
    }

    // --- STEP 1: ANALYZE DOCUMENT ---
    analyzeBtn.addEventListener('click', async () => {
        analyzeBtn.disabled = true;
        analyzeBtnText.textContent = 'Scanning...';
        analyzeBtnIcon.classList.add('hidden');
        analyzeBtnLoader.classList.remove('hidden');
        analyzeStatus.classList.remove('hidden');

        const formData = new FormData();
        if (currentInputMode === 'uploadTab') {
            formData.append('file', selectedFile);
        } else {
            formData.append('raw_text', rawTextInput.value);
        }

        const documentType = document.querySelector('input[name="documentType"]:checked').value;
        formData.append('document_type', documentType);
        if (documentType === 'single_chapter') {
            const chapterName = document.getElementById('chapterNameInput').value.trim() || 'Single Chapter';
            formData.append('chapter_name', chapterName);
        }

        try {
            const response = await fetch('/api/analyze-document', { method: 'POST', body: formData });
            const data = await response.json();

            if (response.ok) {
                chaptersData = data.chapters;
                renderChapterCards();
                
                // Switch UI
                inputArea.classList.add('hidden');
                chapterArea.classList.remove('hidden');
                step1.classList.remove('active');
                step1.querySelector('.step-icon').style.backgroundColor = 'var(--success)';
                step1.nextElementSibling.classList.add('filled');
                step2.classList.add('active');
            } else {
                alert(`Error: ${data.detail || 'Failed to analyze'}`);
            }
        } catch (err) {
            console.error(err); alert('Failed to connect to server.');
        } finally {
            analyzeBtn.disabled = false;
            analyzeBtnText.textContent = 'Analyze Document';
            analyzeBtnIcon.classList.remove('hidden');
            analyzeBtnLoader.classList.add('hidden');
            analyzeStatus.classList.add('hidden');
        }
    });

    function renderChapterCards() {
        chapterGrid.innerHTML = '';
        chaptersData.forEach((chapter) => {
            const card = document.createElement('div');
            card.className = 'chapter-card';
            
            const info = document.createElement('div');
            info.className = 'chapter-info';
            info.innerHTML = `<h3>${chapter.title}</h3><p>Length: ~${Math.round(chapter.content.length / 1000)}k characters</p>`;
            
            const genBtn = document.createElement('button');
            genBtn.className = 'chapter-generate-btn';
            genBtn.innerHTML = `<i class="ph-bold ph-magic-wand"></i> Generate`;
            
            genBtn.addEventListener('click', () => generateChapterNotes(chapter.id, chapter.title, chapter.content, genBtn));
            
            card.appendChild(info);
            card.appendChild(genBtn);
            chapterGrid.appendChild(card);
        });
    }

    // --- STEP 2: GENERATE CHAPTER NOTES ---
    async function generateChapterNotes(chapterId, title, content, btn) {
        // Disable all buttons in grid
        document.querySelectorAll('.chapter-generate-btn').forEach(b => b.disabled = true);
        
        const originalHtml = btn.innerHTML;
        btn.innerHTML = `<div class="loader" style="width:14px;height:14px;border-width:2px;"></div> Working...`;

        try {
            const response = await fetch('/api/generate-chapter', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ content: content })
            });
            const data = await response.json();

            if (response.ok) {
                // Render Result
                resultChapterTitle.textContent = title;
                documentContent.innerHTML = data.html_content;
                
                // Hide chapters, show results
                chapterArea.classList.add('hidden');
                resultArea.classList.remove('hidden');
                
                step2.classList.remove('active');
                step2.querySelector('.step-icon').style.backgroundColor = 'var(--success)';
                step2.nextElementSibling.classList.add('filled');
                step3.classList.add('active');

                // Try rendering mermaid
                try {
                    await mermaid.run({ querySelector: '.mermaid' });
                } catch (e) {
                    console.error("Mermaid parsing error:", e);
                }

                // Scroll top
                resultArea.scrollIntoView({ behavior: 'smooth' });
            } else {
                alert(`Error: ${data.detail || 'Generation failed'}`);
            }
        } catch (err) {
            console.error(err); alert('Failed to connect to server.');
        } finally {
            document.querySelectorAll('.chapter-generate-btn').forEach(b => b.disabled = false);
            btn.innerHTML = originalHtml;
        }
    }

    // --- STEP 3: DOWNLOAD PDF ---
    downloadBtn.addEventListener('click', () => {
        const element = document.getElementById('documentContent');
        const opt = {
            margin:       15,
            filename:     `${resultChapterTitle.textContent.replace(/\s+/g, '_')}_Notes.pdf`,
            image:        { type: 'jpeg', quality: 0.98 },
            html2canvas:  { scale: 2 },
            jsPDF:        { unit: 'mm', format: 'a4', orientation: 'portrait' }
        };

        const originalHtml = downloadBtn.innerHTML;
        downloadBtn.innerHTML = '<div class="loader" style="width:14px;height:14px;border-width:2px;"></div> Generating PDF...';
        downloadBtn.disabled = true;

        html2pdf().set(opt).from(element).save().then(() => {
            downloadBtn.innerHTML = originalHtml;
            downloadBtn.disabled = false;
        });
    });

    // Navigation Buttons
    backToInputBtn.addEventListener('click', () => {
        chapterArea.classList.add('hidden');
        inputArea.classList.remove('hidden');
        step2.classList.remove('active');
        step1.classList.add('active');
        step1.querySelector('.step-icon').style.backgroundColor = '';
        step1.nextElementSibling.classList.remove('filled');
    });

    backToChaptersBtn.addEventListener('click', () => {
        resultArea.classList.add('hidden');
        chapterArea.classList.remove('hidden');
        step3.classList.remove('active');
        step2.classList.add('active');
        step2.querySelector('.step-icon').style.backgroundColor = '';
        step2.nextElementSibling.classList.remove('filled');
    });
});
