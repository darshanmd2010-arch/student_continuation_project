/**
 * AI-Based Higher Education Continuation Advisory System
 * Client-side Dynamic Forms, Prediction Presets, and Interactive Visualizations
 */

document.addEventListener('DOMContentLoaded', function () {
    // 1. Dynamic Student Registration Form Branching
    initDynamicStudentForm();

    // 2. Interactive "I don't have this problem" Exclusion Toggles
    initNoProblemToggles();

    // 3. Machine Learning Preset Auto-Fill
    initPredictionPresets();

    // 4. Initialize Analytics Charts if container present
    if (document.getElementById('chartDecisionPie')) {
        loadAnalyticsCharts();
    }
});

/**
 * Handles mutual exclusivity between "I don't have this problem" and problem checkboxes.
 */
function initNoProblemToggles() {
    const noBarrierChecks = document.querySelectorAll('.no-barrier-check');
    const reasonItemChecks = document.querySelectorAll('.reason-item-check');

    noBarrierChecks.forEach(noCheck => {
        noCheck.addEventListener('change', function () {
            const group = this.getAttribute('data-group');
            if (this.checked) {
                // Uncheck all item checkboxes in this category
                document.querySelectorAll(`.reason-item-check[data-group="${group}"]`).forEach(chk => {
                    chk.checked = false;
                });

                // Update diagnostic questions if Financial or Family
                if (group === 'Financial') {
                    const selFin = document.getElementById('select_financial_affecting');
                    const selAid = document.getElementById('select_interest_finaid');
                    const selSch = document.getElementById('select_interest_schol');
                    if (selFin) selFin.value = 'No';
                    if (selAid) selAid.value = 'No';
                    if (selSch) selSch.value = 'No';
                } else if (group === 'Family') {
                    const selFam = document.getElementById('select_need_work');
                    if (selFam) selFam.value = 'No';
                }
            }
        });
    });

    reasonItemChecks.forEach(itemCheck => {
        itemCheck.addEventListener('change', function () {
            if (this.checked) {
                const group = this.getAttribute('data-group');
                const noCheck = document.querySelector(`.no-barrier-check[data-group="${group}"]`);
                if (noCheck) noCheck.checked = false;

                if (group === 'Financial') {
                    const selFin = document.getElementById('select_financial_affecting');
                    if (selFin) selFin.value = 'Yes';
                } else if (group === 'Family') {
                    const selFam = document.getElementById('select_need_work');
                    if (selFam) selFam.value = 'Yes';
                }
            }
        });
    });
}

/**
 * Handles Dynamic Display of Continue / Not Continue / Not Sure sub-forms.
 */
function initDynamicStudentForm() {
    const radios = document.querySelectorAll('input[name="higher_education_decision"]');
    const secContinue = document.getElementById('section-continue');
    const secNotContinue = document.getElementById('section-not-continue');
    const secNotSure = document.getElementById('section-not-sure');
    const cardOptions = document.querySelectorAll('.choice-card');

    if (!radios.length || !secContinue) return;

    function updateFormVisibility(val) {
        // Reset card borders
        cardOptions.forEach(c => c.classList.remove('active'));

        // Hide all conditional sections
        secContinue.style.display = 'none';
        secNotContinue.style.display = 'none';
        secNotSure.style.display = 'none';

        // Toggle required attributes dynamically
        toggleRequired(secContinue, false);
        toggleRequired(secNotContinue, false);
        toggleRequired(secNotSure, false);

        if (val === 'Yes') {
            secContinue.style.display = 'block';
            toggleRequired(secContinue, true);
            const activeCard = document.querySelector('[data-choice="Yes"]');
            if (activeCard) activeCard.classList.add('active');
        } else if (val === 'No') {
            secNotContinue.style.display = 'block';
            const activeCard = document.querySelector('[data-choice="No"]');
            if (activeCard) activeCard.classList.add('active');
        } else if (val === 'Not Sure') {
            secNotSure.style.display = 'block';
            const activeCard = document.querySelector('[data-choice="Not Sure"]');
            if (activeCard) activeCard.classList.add('active');
        }
    }

    function toggleRequired(container, isRequired) {
        const requiredInputs = container.querySelectorAll('[data-dynamic-required="true"]');
        requiredInputs.forEach(input => {
            if (isRequired) {
                input.setAttribute('required', 'required');
            } else {
                input.removeAttribute('required');
            }
        });
    }

    radios.forEach(radio => {
        radio.addEventListener('change', function () {
            updateFormVisibility(this.value);
        });
        if (radio.checked) {
            updateFormVisibility(radio.value);
        }
    });

    // Allow clicking the outer card box to check the radio
    cardOptions.forEach(card => {
        card.addEventListener('click', function () {
            const radio = this.querySelector('input[type="radio"]');
            if (radio) {
                radio.checked = true;
                updateFormVisibility(radio.value);
            }
        });
    });
}

/**
 * Loads interactive presets or registered MySQL student attributes into the ML Prediction form.
 */
function initPredictionPresets() {
    const presetSelect = document.getElementById('presetSelector');
    const studentSelect = document.getElementById('studentSelector');
    const form = document.getElementById('predictionForm');
    if (!form) return;

    function applyPredictionData(payload, studentIdVal = '') {
        if (!payload || !payload.data) return;
        const data = payload.data;

        for (const [field, val] of Object.entries(data)) {
            const input = form.querySelector(`[name="${field}"]`);
            if (input) {
                input.value = val;
            }
        }

        const refInput = form.querySelector('[name="student_ref"]');
        if (refInput && payload.name) {
            refInput.value = payload.name;
        }
        const hiddenId = document.getElementById('selectedStudentIdInput');
        if (hiddenId) {
            hiddenId.value = studentIdVal;
        }
    }

    if (presetSelect) {
        presetSelect.addEventListener('change', function () {
            const key = this.value;
            if (!key) return;
            if (studentSelect) studentSelect.value = '';

            fetch(`/prediction/api/preset/${key}`)
                .then(res => res.json())
                .then(preset => applyPredictionData(preset, ''))
                .catch(err => console.error('Failed to load preset:', err));
        });
    }

    if (studentSelect) {
        studentSelect.addEventListener('change', function () {
            const studentId = this.value;
            if (!studentId) return;
            if (presetSelect) presetSelect.value = '';

            fetch(`/prediction/api/student/${encodeURIComponent(studentId)}`)
                .then(res => res.json())
                .then(studentPayload => applyPredictionData(studentPayload, studentId))
                .catch(err => console.error('Failed to load registered student:', err));
        });
    }
}

/**
 * Fetches real database statistics from API and initializes Chart.js visualisations.
 */
function loadAnalyticsCharts() {
    fetch('/analytics/api/charts')
        .then(res => res.json())
        .then(data => {
            if (data.error) {
                console.error('Analytics API error:', data.error);
                return;
            }

            // Chart 1: Decision Pie
            if (document.getElementById('chartDecisionPie')) {
                new Chart(document.getElementById('chartDecisionPie'), {
                    type: 'pie',
                    data: data.chart1_decision,
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { position: 'bottom' }
                        }
                    }
                });
            }

            // Chart 2: Top Dropout Reasons
            if (document.getElementById('chartTopReasons')) {
                new Chart(document.getElementById('chartTopReasons'), {
                    type: 'bar',
                    data: data.chart2_top_reasons,
                    options: {
                        indexAxis: 'y',
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { display: false } },
                        scales: { x: { beginAtZero: true } }
                    }
                });
            }

            // Chart 3: Financial Problems Doughnut
            if (document.getElementById('chartFinancialDoughnut')) {
                new Chart(document.getElementById('chartFinancialDoughnut'), {
                    type: 'doughnut',
                    data: data.chart3_financial,
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { position: 'bottom' } }
                    }
                });
            }

            // Chart 4: Academic Reasons Bar
            if (document.getElementById('chartAcademicBar')) {
                new Chart(document.getElementById('chartAcademicBar'), {
                    type: 'bar',
                    data: data.chart4_academic,
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { display: false } },
                        scales: { y: { beginAtZero: true } }
                    }
                });
            }

            // Chart 5: Family Reasons Bar
            if (document.getElementById('chartFamilyBar')) {
                new Chart(document.getElementById('chartFamilyBar'), {
                    type: 'bar',
                    data: data.chart5_family,
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { display: false } },
                        scales: { y: { beginAtZero: true } }
                    }
                });
            }

            // Chart 6: Preferred Courses Pie
            if (document.getElementById('chartCoursesPie')) {
                new Chart(document.getElementById('chartCoursesPie'), {
                    type: 'pie',
                    data: data.chart6_courses,
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { position: 'bottom' } }
                    }
                });
            }

            // Chart 7: Scholarship Willingness Bar
            if (document.getElementById('chartScholarshipBar')) {
                new Chart(document.getElementById('chartScholarshipBar'), {
                    type: 'bar',
                    data: data.chart7_scholarship,
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { display: false } },
                        scales: { y: { beginAtZero: true } }
                    }
                });
            }

            // Chart 8: Registration Timeline Line
            if (document.getElementById('chartTimelineLine')) {
                new Chart(document.getElementById('chartTimelineLine'), {
                    type: 'line',
                    data: data.chart8_timeline,
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { display: false } },
                        scales: { y: { beginAtZero: true } }
                    }
                });
            }

            // Chart 9: ML Predictions Outcomes Bar
            if (document.getElementById('chartMLPredsBar')) {
                new Chart(document.getElementById('chartMLPredsBar'), {
                    type: 'bar',
                    data: data.chart9_ml_preds,
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { display: false } },
                        scales: { y: { beginAtZero: true } }
                    }
                });
            }
        })
        .catch(err => console.error('Error loading chart data:', err));
}
