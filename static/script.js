document.addEventListener('DOMContentLoaded', () => {
    const pagesContainer = document.getElementById('pages-container');
    const addPageBtn = document.getElementById('add-page-btn');
    const generateBtn = document.getElementById('generate-btn');
    const pageTemplate = document.getElementById('page-template');
    const outputArea = document.getElementById('output-area');
    const handwritingOutput = document.getElementById('handwriting-output');
    const downloadPngBtn = document.getElementById('download-png-btn');
    const downloadPdfBtn = document.getElementById('download-pdf-btn');
    const btnText = document.querySelector('.btn-text');
    const spinner = document.querySelector('.spinner');
    const modeToggle = document.getElementById('mode-toggle');
    const themeToggle = document.getElementById('theme-toggle');

    let pageCount = 0;

    const addPage = () => {
        pageCount++;
        const newPage = pageTemplate.content.cloneNode(true);
        const pageEditor = newPage.querySelector('.page-editor');
        
        const removeBtn = newPage.querySelector('.remove-page-btn');
        removeBtn.addEventListener('click', () => {
            pageEditor.remove();
            updatePageTitles();
        });

        pagesContainer.appendChild(newPage);
        updatePageTitles();

        const backgroundSelect = pageEditor.querySelector('.background-select');
        if (backgroundSelect) {
            backgroundSelect.value = 'default_white';
        }
    };

    const updatePageTitles = () => {
        const pages = pagesContainer.querySelectorAll('.page-editor');
        pageCount = pages.length;
        pages.forEach((page, index) => {
            page.querySelector('.page-title').textContent = `Page ${index + 1}`;
            page.querySelector('.remove-page-btn').style.display = pages.length > 1 ? 'block' : 'none';
        });
    };

    const generateDocument = async () => {
        const pages = pagesContainer.querySelectorAll('.page-editor');
        if (pages.length === 0) {
            alert('Please add at least one page.');
            return;
        }

        const pagesData = [];
        pages.forEach(page => {
            const text = page.querySelector('.text-input').value.trim();
            if (text) {
                pagesData.push({
                    text: text,
                    font: page.querySelector('.font-select').value,
                    color: page.querySelector('.color-select').value,
                    background: page.querySelector('.background-select').value
                });
            }
        });

        if (pagesData.length === 0) {
            alert('Please write some text on at least one page.');
            return;
        }

        generateBtn.disabled = true;
        btnText.textContent = 'Generating...';
        spinner.style.display = 'block';
        outputArea.style.display = 'none';

        try {
            const response = await fetch('/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ pages: pagesData, mode: 'basic' }),
            });
            const data = await response.json();

            if (data.success) {
                handwritingOutput.innerHTML = `<img src="${data.preview_image_url}" alt="Generated Handwriting Preview">`;
                downloadPngBtn.href = data.png_url;
                downloadPdfBtn.href = data.pdf_url;
                outputArea.style.display = 'block';
                outputArea.scrollIntoView({ behavior: 'smooth' });
            } else {
                alert(`Error: ${data.message}`);
            }
        } catch (error) {
            console.error('Fetch error:', error);
            alert('An error occurred while communicating with the server.');
        } finally {
            generateBtn.disabled = false;
            btnText.textContent = 'Generate Document';
            spinner.style.display = 'none';
        }
    };
    
    const handleModeToggle = () => {
        if (modeToggle.checked) {
            alert('Advanced AI model generation is coming soon!');
            modeToggle.checked = false;
        }
    };

    const applyTheme = (isDark) => {
        document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light');
        localStorage.setItem('theme', isDark ? 'dark' : 'light');
        themeToggle.checked = isDark;
    };

    addPageBtn.addEventListener('click', addPage);
    generateBtn.addEventListener('click', generateDocument);
    modeToggle.addEventListener('change', handleModeToggle);
    themeToggle.addEventListener('change', (e) => applyTheme(e.target.checked));
    
    addPage();
    const savedTheme = localStorage.getItem('theme') === 'dark';
    applyTheme(savedTheme);
});