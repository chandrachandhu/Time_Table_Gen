const DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT"];

const COLOR_PALETTE = [
    "#b91c1c", // Red
    "#1d4ed8", // Blue
    "#0f766e", // Teal
    "#b45309", // Amber
    "#6d28d9", // Purple
    "#be185d", // Pink
    "#047857", // Green
    "#4338ca", // Indigo
    "#1e293b"  // Slatepyth
];

// Initial pre-filled state matching the user's image
const defaultState = {
    "MON": [
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false }
    ],
    "TUE": [
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false }
    ],
    "WED": [
        { subject: "", isLab: false},
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false }
    ],
    "THU": [
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false }
    ],
    "FRI": [
        { subject: "", isLab: true },
        { subject: "", isLab: true },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false }
    ],
    "SAT": [
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false },
        { subject: "", isLab: false }
    ]
};

// Map to store subject-color relationships
let subjectColors = {
    "DS CAD-2": "#b91c1c",
    "DS LAB CAD-2 LAB 8": "#b91c1c",
    "DS CAD-1": "#1d4ed8",
    "DS LAB CAD-1 LAB 9": "#1d4ed8"
};

let gridData = JSON.parse(JSON.stringify(defaultState));

// Create cell editor markup
function createCellMarkup(day, startIndex, colspan) {
    const wrapper = document.createElement('div');
    wrapper.classList.add('cell-input-wrapper');
    
    // Subject Input
    const input = document.createElement('input');
    input.type = 'text';
    input.classList.add('subject-input');
    input.placeholder = colspan > 1 ? `Lab Subject` : `Subject`;
    input.value = gridData[day][startIndex].subject;
    
    // Synchronize subject value on type
    input.addEventListener('input', (e) => {
        const val = e.target.value;
        // Apply text to all periods covered by this span
        for (let offset = 0; offset < colspan; offset++) {
            gridData[day][startIndex + offset].subject = val;
        }
        updateSubjectColors();
        applySubjectColorsToInputs();
    });
    
    wrapper.appendChild(input);
    
    // Checkboxes / controls
    const controls = document.createElement('div');
    controls.classList.add('cell-controls');
    
    if (colspan === 1) {
        // Single period: Show "Lab" checkbox
        const idx = startIndex;
        const label = document.createElement('label');
        label.classList.add('lab-checkbox-label');
        if (gridData[day][idx].isLab) {
            label.classList.add('checked');
        }
        
        const chk = document.createElement('input');
        chk.type = 'checkbox';
        chk.checked = gridData[day][idx].isLab;
        chk.addEventListener('change', (e) => {
            gridData[day][idx].isLab = e.target.checked;
            renderTable();
        });
        
        label.appendChild(chk);
        label.appendChild(document.createTextNode('Lab'));
        controls.appendChild(label);
    } else {
        // Merged periods: Show checkbox for each period in the span
        for (let offset = 0; offset < colspan; offset++) {
            const idx = startIndex + offset;
            const label = document.createElement('label');
            label.classList.add('lab-checkbox-label', 'checked');
            
            const chk = document.createElement('input');
            chk.type = 'checkbox';
            chk.checked = true;
            chk.addEventListener('change', (e) => {
                gridData[day][idx].isLab = e.target.checked;
                renderTable();
            });
            
            label.appendChild(chk);
            label.appendChild(document.createTextNode(`P${idx + 1}`));
            controls.appendChild(label);
        }
    }
    
    wrapper.appendChild(controls);
    return wrapper;
}

// Render the grid table rows dynamically based on the state
function renderTable() {
    const tbody = document.getElementById('timetable-tbody');
    tbody.innerHTML = '';
    
    DAYS.forEach(day => {
        const tr = document.createElement('tr');
        
        // Add Day header cell
        const th = document.createElement('th');
        th.textContent = day;
        tr.appendChild(th);
        
        const periods = gridData[day];
        let i = 0;
        while (i < 7) {
            const period = periods[i];
            
            if (!period.isLab) {
                // Normal unmerged cell
                const td = document.createElement('td');
                td.appendChild(createCellMarkup(day, i, 1));
                tr.appendChild(td);
                i++;
            } else {
                // Find consecutive run of lab checked boxes
                let start = i;
                let end = i;
                while (end < 6 && periods[end + 1].isLab) {
                    end++;
                }
                const colspan = end - start + 1;
                
                const td = document.createElement('td');
                if (colspan > 1) {
                    td.setAttribute('colspan', colspan);
                    td.classList.add('merged-cell');
                }
                td.appendChild(createCellMarkup(day, start, colspan));
                tr.appendChild(td);
                
                i = end + 1;
            }
        }
        
        tbody.appendChild(tr);
    });
    
    updateSubjectColors();
    applySubjectColorsToInputs();
}

// Scans grid for subjects and updates colors mapping
function updateSubjectColors() {
    const currentSubjects = new Set();
    
    // Find all active non-empty subjects
    DAYS.forEach(day => {
        gridData[day].forEach(period => {
            const subj = period.subject.trim();
            if (subj) {
                currentSubjects.add(subj.toUpperCase());
            }
        });
    });
    
    // Remove subjects no longer in use
    Object.keys(subjectColors).forEach(subj => {
        if (!currentSubjects.has(subj)) {
            delete subjectColors[subj];
        }
    });
    
    // Assign colors to new subjects
    let colorIndex = 0;
    currentSubjects.forEach(subj => {
        if (!subjectColors[subj]) {
            // Find a color that isn't heavily used or pick the next color from palette
            subjectColors[subj] = COLOR_PALETTE[colorIndex % COLOR_PALETTE.length];
        }
        colorIndex++;
    });
    
    renderSubjectPalette();
}

// Render the palette sidebar
function renderSubjectPalette() {
    const listContainer = document.getElementById('subject-list');
    listContainer.innerHTML = '';
    
    const subjects = Object.keys(subjectColors);
    
    if (subjects.length === 0) {
        listContainer.innerHTML = `
            <div class="no-subjects">
                <i class="fa-solid fa-info-circle"></i> Type subjects in the grid to customize colors.
            </div>
        `;
        return;
    }
    
    subjects.forEach(subj => {
        const item = document.createElement('div');
        item.classList.add('subject-color-item');
        
        const nameSpan = document.createElement('span');
        nameSpan.classList.add('subject-name-tag');
        nameSpan.textContent = subj;
        nameSpan.style.color = subjectColors[subj];
        
        const pickerWrapper = document.createElement('div');
        pickerWrapper.classList.add('color-picker-wrapper');
        
        const colorText = document.createElement('span');
        colorText.classList.add('color-value-text');
        colorText.textContent = subjectColors[subj];
        
        const colorInput = document.createElement('input');
        colorInput.type = 'color';
        colorInput.classList.add('color-input');
        colorInput.value = subjectColors[subj];
        colorInput.addEventListener('input', (e) => {
            const newColor = e.target.value;
            subjectColors[subj] = newColor;
            colorText.textContent = newColor;
            nameSpan.style.color = newColor;
            applySubjectColorsToInputs();
        });
        
        pickerWrapper.appendChild(colorText);
        pickerWrapper.appendChild(colorInput);
        
        item.appendChild(nameSpan);
        item.appendChild(pickerWrapper);
        
        listContainer.appendChild(item);
    });
}

// Apply text colors to inputs inside the grid based on subjectColors
function applySubjectColorsToInputs() {
    const rows = document.querySelectorAll('#timetable-tbody tr');
    
    rows.forEach((tr, dayIdx) => {
        const day = DAYS[dayIdx];
        const inputs = tr.querySelectorAll('.subject-input');
        
        // Map DOM inputs back to grid cell starting points
        const periods = gridData[day];
        let inputIdx = 0;
        let i = 0;
        
        while (i < 7) {
            const period = periods[i];
            const currentInput = inputs[inputIdx];
            
            if (currentInput) {
                const subj = period.subject.trim().toUpperCase();
                if (subj && subjectColors[subj]) {
                    currentInput.style.color = subjectColors[subj];
                } else {
                    currentInput.style.color = 'var(--text-main)';
                }
            }
            
            if (!period.isLab) {
                i++;
            } else {
                let end = i;
                while (end < 6 && periods[end + 1].isLab) {
                    end++;
                }
                i = end + 1;
            }
            inputIdx++;
        }
    });
}

// Build export data package
function getGridDataForExport() {
    const exportData = {};
    
    DAYS.forEach(day => {
        exportData[day] = [];
        const periods = gridData[day];
        let i = 0;
        while (i < 7) {
            const period = periods[i];
            if (!period.isLab) {
                const subj = period.subject.trim();
                const color = subjectColors[subj.toUpperCase()] || "#000000";
                exportData[day].push({
                    colspan: 1,
                    subject: subj,
                    isLab: false,
                    color: color
                });
                i++;
            } else {
                let start = i;
                let end = i;
                while (end < 6 && periods[end + 1].isLab) {
                    end++;
                }
                const colspan = end - start + 1;
                const subj = periods[start].subject.trim();
                const color = subjectColors[subj.toUpperCase()] || "#000000";
                
                exportData[day].push({
                    colspan: colspan,
                    subject: subj,
                    isLab: true,
                    color: color
                });
                i = end + 1;
            }
        }
    });
    
    return exportData;
}

// Send API request and download generated timetable file
function downloadTimetable(format) {
    const facultyName = document.getElementById('faculty-name').value.trim();
    const grid_data = getGridDataForExport();
    
    const payload = {
        faculty_name: facultyName,
        grid_data: grid_data,
        format: format
    };
    
    const btn = document.getElementById('generate-btn');
    const originalText = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Generating...`;
    
    fetch('/generate', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Server error generating timetable.');
        }
        return response.blob();
    })
    .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        
        const fileExt = format === 'pdf' ? 'pdf' : 'docx';
        const nameSafe = facultyName.replace(/\s+/g, '_') || 'Faculty';
        a.download = `Timetable_${nameSafe}.${fileExt}`;
        
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        a.remove();
    })
    .catch(error => {
        alert('Error: ' + error.message);
    })
    .finally(() => {
        btn.disabled = false;
        btn.innerHTML = originalText;
    });
}

// Event Listeners
document.getElementById('export-pdf').addEventListener('click', (e) => {
    e.preventDefault();
    downloadTimetable('pdf');
});

document.getElementById('export-docx').addEventListener('click', (e) => {
    e.preventDefault();
    downloadTimetable('docx');
});

document.getElementById('reset-btn').addEventListener('click', () => {
    if (confirm("Are you sure you want to clear the entire grid?")) {
        gridData = {};
        DAYS.forEach(day => {
            gridData[day] = [];
            for (let i = 0; i < 7; i++) {
                gridData[day].push({ subject: "", isLab: false });
            }
        });
        subjectColors = {};
        renderTable();
    }
});

// Initialize on page load
window.addEventListener('DOMContentLoaded', () => {
    renderTable();
});
