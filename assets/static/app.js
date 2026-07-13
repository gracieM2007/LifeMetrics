const sections = document.querySelectorAll('.nav-item');
const panels = document.querySelectorAll('.panel');
const statusPill = document.querySelector('.status-pill');
const habitForm = document.getElementById('habit-form');
const formMessage = document.getElementById('form-message');
const clearButton = document.getElementById('clear-form');
const exportButton = document.getElementById('export-data');
const resetButton = document.getElementById('reset-data');

const sleepValue = document.getElementById('sleep-value');
const studyValue = document.getElementById('study-value');
const exerciseValue = document.getElementById('exercise-value');
const moodValue = document.getElementById('mood-value');
const waterValue = document.getElementById('water-value');
const habitScore = document.getElementById('habit-score');
const recentActivity = document.getElementById('recent-activity');
const insightList = document.getElementById('insight-list');
const weatherCard = document.getElementById('weather-card');

const wellnessCanvas = document.getElementById('wellness-ring');
const sleepCanvas = document.getElementById('sleep-chart');
const studyCanvas = document.getElementById('study-trend');
const comparisonCanvas = document.getElementById('comparison-chart');
const heatmapCanvas = document.getElementById('heatmap-chart');

let wellnessChart;
let sleepChart;
let studyChart;
let comparisonChart;
let heatmapChart;

const accentColors = {
    sleep: '#4fc3f7',
    study: '#ba68c8',
    exercise: '#66bb6a',
    mood: '#ffd54f',
    water: '#26c6da',
};

const appShell = document.querySelector('.app-shell');

function setActiveSection(name) {
    sections.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.section === name);
    });
    panels.forEach(panel => {
        panel.classList.toggle('active', panel.id === name);
    });
    if (name === 'dashboard') {
        loadDashboard();
        loadMetrics();
    }
    if (name === 'habits') {
        loadAnalytics();
    }
    if (name === 'analytics') {
        requestAnimationFrame(() => loadAnalytics());
    }
    if (name === 'insights') {
        loadInsights();
    }
}

sections.forEach(button => {
    button.addEventListener('click', () => {
        setActiveSection(button.dataset.section);
    });
});

function fetchApi(path, options = {}) {
    return fetch(path, options).then(async res => {
        const json = await res.json();
        if (!json.success) {
            throw new Error(json.message || 'Request failed');
        }
        return json.payload;
    });
}

function updateSummary(data) {
    const latest = data.latest || {};
    const safeNum = value => Number(value || 0).toFixed(1);
    sleepValue.textContent = safeNum(latest.sleep_hours);
    studyValue.textContent = safeNum(latest.study_hours);
    exerciseValue.textContent = Number(latest.exercise_minutes || 0).toFixed(0);
    moodValue.textContent = safeNum(latest.mood_rating);
    waterValue.textContent = safeNum(latest.water_intake_liters);
    habitScore.textContent = `${Number(data.score || 0).toFixed(0)} / 100`;
    recentActivity.innerHTML = (data.recent || []).map(row => `
        <div class="insight-item">
            <strong>${row.date}</strong> • Sleep ${safeNum(row.sleep_hours)}h • Study ${safeNum(row.study_hours)}h • Mood ${safeNum(row.mood_rating)}/10
        </div>
    `).join('');
}

function getChartColor(index) {
    return [accentColors.sleep, accentColors.study, accentColors.exercise, accentColors.mood, accentColors.water][index % 5];
}

function initializeCharts() {
    wellnessChart = new Chart(wellnessCanvas, {
        type: 'doughnut',
        data: {
            labels: ['Vitality', 'Remaining'],
            datasets: [{
                data: [78, 22],
                backgroundColor: ['rgba(79,195,247,0.92)', 'rgba(255,255,255,0.08)'],
                borderWidth: 0,
            }],
        },
        options: {
            cutout: '72%',
            responsive: true,
            animation: { duration: 1100 },
            plugins: {
                legend: { display: false },
            },
        },
    });

    sleepChart = new Chart(sleepCanvas, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Sleep Hours',
                data: [7, 6.5, 8, 7.5, 6, 7, 7.8],
                borderColor: accentColors.sleep,
                backgroundColor: 'rgba(79, 195, 247, 0.2)',
                fill: true,
                tension: 0.35,
                pointRadius: 4,
            }],
        },
        options: {
            responsive: true,
            animation: { duration: 900 },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#ccc' } },
                y: { grid: { color: 'rgba(255,255,255,0.08)' }, ticks: { color: '#ccc' } },
            },
            plugins: { legend: { display: false } },
        },
    });

    studyChart = new Chart(studyCanvas, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Study Hours',
                data: [2.5, 3, 2, 3.5, 2, 3, 2.8],
                borderColor: accentColors.study,
                backgroundColor: 'rgba(186, 104, 200, 0.18)',
                fill: true,
                tension: 0.35,
                pointRadius: 4,
            }],
        },
        options: {
            responsive: true,
            animation: { duration: 900 },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#ccc' } },
                y: { grid: { color: 'rgba(255,255,255,0.08)' }, ticks: { color: '#ccc' } },
            },
            plugins: { legend: { display: false } },
        },
    });

    comparisonChart = new Chart(comparisonCanvas, {
        type: 'bar',
        data: {
            labels: ['Sleep', 'Study', 'Exercise', 'Mood', 'Water'],
            datasets: [{
                label: 'Score breakdown',
                data: [7.8, 3, 45, 6.5, 2.2],
                backgroundColor: [
                    accentColors.sleep,
                    accentColors.study,
                    accentColors.exercise,
                    accentColors.mood,
                    accentColors.water,
                ],
            }],
        },
        options: {
            responsive: true,
            animation: { duration: 900 },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#ccc' } },
                y: { grid: { color: 'rgba(255,255,255,0.08)' }, ticks: { color: '#ccc' } },
            },
            plugins: { legend: { display: false } },
        },
    });

    heatmapChart = new Chart(heatmapCanvas, {
        type: 'bar',
        data: {
            labels: ['Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5', 'Day 6', 'Day 7'],
            datasets: [{
                label: 'Habit Score',
                data: [72, 76, 68, 80, 70, 75, 78],
                backgroundColor: [
                    'rgba(102,187,106,0.65)',
                    'rgba(102,187,106,0.75)',
                    'rgba(102,187,106,0.55)',
                    'rgba(102,187,106,0.85)',
                    'rgba(102,187,106,0.6)',
                    'rgba(102,187,106,0.72)',
                    'rgba(102,187,106,0.8)',
                ],
            }],
        },
        options: {
            responsive: true,
            animation: { duration: 900 },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#ccc' } },
                y: { grid: { color: 'rgba(255,255,255,0.08)' }, ticks: { color: '#ccc' }, min: 0, max: 100 },
            },
            plugins: { legend: { display: false } },
        },
    });
}

function updateCharts(entries) {
    const labels = entries.map(entry => entry.date || '');
    const sleepData = entries.map(entry => Number(entry.sleep_hours) || 0);
    const studyData = entries.map(entry => Number(entry.study_hours) || 0);
    const latest = entries[entries.length - 1] || { sleep_hours: 0, study_hours: 0, exercise_minutes: 0, mood_rating: 0, water_intake_liters: 0 };
    const comparisonData = [
        Number(latest.sleep_hours) || 0,
        Number(latest.study_hours) || 0,
        Number(latest.exercise_minutes) || 0,
        Number(latest.mood_rating) || 0,
        Number(latest.water_intake_liters) || 0,
    ];
    const scores = entries.map(entry => {
        const score = (
            Math.min(Number(entry.sleep_hours) / 8.0, 1) +
            Math.min(Number(entry.study_hours) / 4.0, 1) +
            Math.min(Number(entry.exercise_minutes) / 45.0, 1) +
            Math.min(Number(entry.mood_rating) / 10.0, 1) +
            Math.min(Number(entry.water_intake_liters) / 2.5, 1)
        ) * 20;
        return Number.isFinite(score) ? Math.round(score) : 0;
    });

    sleepChart.data.labels = labels;
    sleepChart.data.datasets[0].data = sleepData;
    studyChart.data.labels = labels;
    studyChart.data.datasets[0].data = studyData;
    comparisonChart.data.datasets[0].data = comparisonData;
    heatmapChart.data.labels = labels.length ? labels : ['No Data'];
    heatmapChart.data.datasets[0].data = scores.length ? scores : [0];
    heatmapChart.data.datasets[0].backgroundColor = scores.map(score => {
        const intensity = Math.min(Math.max(score / 100, 0.2), 1);
        return `rgba(102,187,106,${0.35 + intensity * 0.4})`;
    });

    const wellnessValue = scores.length ? Math.round(scores[scores.length - 1] * 0.95) : 68;
    wellnessChart.data.datasets[0].data = [wellnessValue, 100 - wellnessValue];
    document.getElementById('wellness-score').textContent = `${wellnessValue}%`;

    sleepChart.update();
    studyChart.update();
    comparisonChart.update();
    heatmapChart.update();
    wellnessChart.update();
}

function renderDefaultAnalytics() {
    if (!sleepChart) initializeCharts();
    updateCharts([{
        date: 'Mon', sleep_hours: 7, study_hours: 2.5, exercise_minutes: 35, mood_rating: 6, water_intake_liters: 2,
    }, {
        date: 'Tue', sleep_hours: 6.5, study_hours: 3, exercise_minutes: 25, mood_rating: 6, water_intake_liters: 1.9,
    }, {
        date: 'Wed', sleep_hours: 8, study_hours: 2, exercise_minutes: 45, mood_rating: 7, water_intake_liters: 2.1,
    }, {
        date: 'Thu', sleep_hours: 7.5, study_hours: 3.5, exercise_minutes: 30, mood_rating: 7, water_intake_liters: 2.2,
    }, {
        date: 'Fri', sleep_hours: 6, study_hours: 2, exercise_minutes: 20, mood_rating: 5, water_intake_liters: 1.8,
    }, {
        date: 'Sat', sleep_hours: 7, study_hours: 3, exercise_minutes: 40, mood_rating: 7, water_intake_liters: 2.3,
    }, {
        date: 'Sun', sleep_hours: 7.8, study_hours: 2.8, exercise_minutes: 38, mood_rating: 7.5, water_intake_liters: 2.0,
    }]);
    document.getElementById('wellness-score').textContent = '78%';
}

function renderCharts(data) {
    if (!sleepChart) initializeCharts();
    updateCharts(data);
}

function loadDashboard() {
    fetchApi('/api/summary').then(data => {
        updateSummary(data);
    }).catch(err => {
        statusPill.textContent = err.message;
    });
    loadWeeklyPlan();
    loadWeather();
}

function loadWeather() {
    if (!weatherCard) return;
    weatherCard.innerHTML = '<div class="weather-loading">Detecting your location and weather…</div>';

    const renderWeather = weather => {
        const temp = Math.round(weather.temp ?? 0);
        const feelsLike = Math.round(weather.feels_like ?? 0);
        const city = weather.city || 'Your location';
        const description = weather.description || 'Clear';
        const humidity = weather.humidity ?? 0;
        const wind = weather.wind ?? 0;
        const icon = weather.icon || '🌤️';
        weatherCard.innerHTML = `
            <div class="weather-main">
                <div class="weather-icon">${icon}</div>
                <div>
                    <div class="weather-city">${city}</div>
                    <div class="weather-temp">${temp}°C</div>
                    <div class="weather-condition">${description}</div>
                </div>
            </div>
            <div class="weather-meta">
                <span>Feels like ${feelsLike}°C</span>
                <span>${humidity}% humidity</span>
                <span>${wind} km/h wind</span>
            </div>
        `;
    };

    const fetchWeather = (lat = null, lon = null) => {
        const qs = lat !== null && lon !== null ? `?lat=${lat}&lon=${lon}` : '';
        fetch(`/api/weather${qs}`)
            .then(async res => {
                const json = await res.json();
                if (!json.success) throw new Error(json.message || 'Weather unavailable');
                renderWeather(json.payload || {});
            })
            .catch(() => {
                weatherCard.innerHTML = '<div class="weather-empty">Weather is temporarily unavailable. Try again in a moment.</div>';
            });
    };

    if (!navigator.geolocation) {
        fetchWeather();
        return;
    }

    navigator.geolocation.getCurrentPosition(
        position => fetchWeather(position.coords.latitude, position.coords.longitude),
        () => fetchWeather()
    );
}

function loadWeeklyPlan() {
    fetchApi('/api/weekly-plan').then(plan => {
        const welcomeCopy = document.getElementById('welcome-copy');
        const goals = plan.goals || [];
        const badges = plan.badges || [];
        if (welcomeCopy && goals.length) {
            welcomeCopy.textContent = goals[0];
        }
        const goalList = document.getElementById('goal-list');
        if (goalList) {
            goalList.innerHTML = goals.map(text => `<div class="goal-pill">${text}</div>`).join('');
        }
        const badgeList = document.getElementById('badge-list');
        if (badgeList) {
            badgeList.innerHTML = badges.map(badge => `
                <div class="badge-pill">
                    <span>${badge.label}</span>
                    <strong>${badge.value}</strong>
                </div>
            `).join('');
        }
    }).catch(() => {
        const goalList = document.getElementById('goal-list');
        if (goalList) {
            goalList.innerHTML = '<div class="goal-pill">Log a few entries to generate your weekly plan.</div>';
        }
    });
}

function loadAnalytics() {
    if (!sleepChart) initializeCharts();
    fetchApi('/api/data').then(data => {
        const entries = data.entries || [];
        renderHabitList(entries);
        if (entries.length === 0) {
            renderDefaultAnalytics();
            return;
        }
        renderCharts(entries.slice(-14));
    }).catch(() => {
        statusPill.textContent = 'Analytics data unavailable.';
        renderDefaultAnalytics();
    });
}

function renderHabitList(entries) {
    const list = document.getElementById('habit-list');
    if (!list) return;
    
    // Calculate streak
    const today = new Date();
    let streak = 0;
    let checkDate = new Date(today);
    
    for (let i = 0; i < 365; i++) {
        const dateStr = checkDate.toISOString().split('T')[0];
        if (entries.some(e => e.date === dateStr)) {
            streak++;
            checkDate.setDate(checkDate.getDate() - 1);
        } else {
            break;
        }
    }
    
    const streakDisplay = document.getElementById('streak-display');
    if (streakDisplay) {
        const streakDays = document.getElementById('streak-days');
        if (streakDays) streakDays.textContent = streak;
    }
    
    if (!entries.length) {
        list.innerHTML = '<div class="no-data-box">No entries logged yet. Add a habit entry to start tracking.</div>';
        return;
    }
    list.innerHTML = entries.slice().reverse().map(row => {
        return `
            <div class="habit-item" data-id="${row.id}">
                <div class="habit-item__details">
                    <strong>${row.date}</strong><br />
                    Sleep ${row.sleep_hours}h • Study ${row.study_hours}h • Exercise ${row.exercise_minutes}m • Mood ${row.mood_rating}/10 • Water ${row.water_intake_liters}L
                </div>
                <div class="habit-item__actions">
                    <button type="button" class="btn btn-secondary delete-entry" data-id="${row.id}">Delete</button>
                </div>
            </div>`;
    }).join('');
    list.querySelectorAll('.delete-entry').forEach(button => {
        button.addEventListener('click', () => {
            const id = button.dataset.id;
            deleteEntry(id);
        });
    });
}

function loadMetrics() {
    fetchApi('/api/metrics').then(data => {
        const metrics = data.metrics;
        document.getElementById('avg-sleep').textContent = metrics.averages.sleep_hours?.toFixed(1) || '0.0';
        document.getElementById('avg-study').textContent = metrics.averages.study_hours?.toFixed(1) || '0.0';
        document.getElementById('avg-mood').textContent = metrics.averages.mood_rating?.toFixed(1) || '0.0';
        document.getElementById('correlation-summary').textContent =
            `Sleep ↔ Study: ${metrics.correlations.sleep_study}, ` +
            `Sleep ↔ Mood: ${metrics.correlations.sleep_mood}, ` +
            `Exercise ↔ Mood: ${metrics.correlations.exercise_mood}`;
    }).catch(() => {
        document.getElementById('correlation-summary').textContent = 'Correlation summary unavailable.';
    });
}

function loadInsights() {
    fetchApi('/api/insights').then(data => {
        const insights = data.insights || [];
        const insightList = document.getElementById('insight-list');
        if (!insightList) return;
        
        if (!insights.length) {
            insightList.innerHTML = '<div class="insight-item">No insights available yet.</div>';
            return;
        }

        const iconMap = {
            'sleep': '😴',
            'mood': '😊',
            'study': '📚',
            'energy': '⚡',
            'progress': '🎉',
            'warning': '⚠️',
            'goal': '🎯',
            'default': '💡'
        };

        insightList.className = 'insights-list-new';
        insightList.innerHTML = insights.map((text, idx) => {
            const category = text.toLowerCase().includes('sleep') ? 'sleep' : 
                            text.toLowerCase().includes('mood') ? 'mood' :
                            text.toLowerCase().includes('study') ? 'study' :
                            text.toLowerCase().includes('improve') || text.toLowerCase().includes('up') ? 'progress' :
                            text.toLowerCase().includes('heads up') || text.toLowerCase().includes('dipped') ? 'warning' : 'default';
            
            const icon = iconMap[category] || iconMap.default;
            const severity = category === 'warning' ? 'alert' : category === 'progress' ? 'positive' : 'neutral';
            const details = `This insight was generated based on your recent habit data. Click to dismiss.`;
            
            return `
                <div class="insight-card" data-idx="${idx}">
                    <div class="insight-head">
                        <div class="insight-icon">${icon}</div>
                        <div class="insight-content">
                            <div class="insight-title">${text}</div>
                            <span class="insight-severity severity-${severity}">${severity}</span>
                            <div class="insight-arrow">▼</div>
                        </div>
                    </div>
                    <div class="insight-details">${details}</div>
                </div>
            `;
        }).join('');

        document.querySelectorAll('.insight-card').forEach(card => {
            card.addEventListener('click', () => {
                card.classList.toggle('expanded');
            });
        });
    }).catch(() => {
        const insightList = document.getElementById('insight-list');
        if (insightList) insightList.innerHTML = '<div class="insight-item">Unable to load insights.</div>';
    });
}

function deleteEntry(id) {
    fetchApi('/api/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id }),
    }).then(() => {
        statusPill.textContent = `Deleted entry`;
        loadDashboard();
        loadAnalytics();
        loadInsights();
        loadMetrics();
    }).catch(err => {
        statusPill.textContent = err.message;
    });
}

habitForm.addEventListener('submit', event => {
    event.preventDefault();
    const formData = new FormData(habitForm);
    const payload = Object.fromEntries(formData.entries());
    fetchApi('/api/entry', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
    }).then(() => {
        formMessage.textContent = 'Entry saved successfully';
        formMessage.style.color = '#4fc3f7';
        loadDashboard();
        loadAnalytics();
        loadInsights();
    }).catch(err => {
        formMessage.textContent = err.message;
        formMessage.style.color = '#f06292';
    });
});

clearButton.addEventListener('click', () => {
    habitForm.reset();
    formMessage.textContent = '';
});

// Quick-add buttons
document.querySelectorAll('.quick-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const field = btn.dataset.field;
        const value = parseFloat(btn.dataset.value);
        const input = habitForm.querySelector(`input[name="${field}"]`);
        if (input) {
            const currentValue = parseFloat(input.value) || 0;
            input.value = (currentValue + value).toFixed(1);
            input.style.backgroundColor = 'rgba(102,187,106,0.2)';
            setTimeout(() => { input.style.backgroundColor = ''; }, 300);
        }
    });
});

exportButton?.addEventListener('click', () => {
    fetch('/api/export').then(async res => {
        if (!res.ok) throw new Error('Export failed');
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = 'habits_export.csv';
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);
        statusPill.textContent = 'Export complete: habits_export.csv';
    }).catch(() => {
        statusPill.textContent = 'Export failed.';
    });
});

resetButton?.addEventListener('click', () => {
    if (!confirm('Reset all habit data? This cannot be undone.')) return;
    fetchApi('/api/reset', { method: 'POST' }).then(() => {
        statusPill.textContent = 'Data reset completed.';
        loadDashboard();
        loadAnalytics();
        loadInsights();
        loadMetrics();
    });
});

const sidebarToggle = document.getElementById('sidebar-toggle');
sidebarToggle?.addEventListener('click', () => {
    appShell.classList.toggle('sidebar-collapsed');
});

const dismissWelcomeButton = document.getElementById('dismiss-welcome');
dismissWelcomeButton?.addEventListener('click', () => {
    document.getElementById('welcome-banner')?.remove();
});

const refreshAnalyticsButton = document.getElementById('refresh-analytics');
refreshAnalyticsButton?.addEventListener('click', () => {
    loadAnalytics();
    statusPill.textContent = 'Analytics refreshed';
});

function appendAiMessage(role, text) {
    const chatMessages = document.getElementById('ai-chat-messages');
    if (!chatMessages) return;
    const message = document.createElement('div');
    message.className = `ai-message ${role}`;
    message.textContent = text;
    chatMessages.appendChild(message);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function toggleAiChat() {
    const panel = document.getElementById('ai-chat-panel');
    if (!panel) return;
    const isHidden = panel.style.display === 'none';
    panel.style.display = isHidden ? 'block' : 'none';
    if (isHidden) {
        const messages = document.getElementById('ai-chat-messages');
        if (messages && !messages.children.length) {
            appendAiMessage('assistant', 'I can review your weekly performance and suggest smarter goals, badges, and recovery steps.');
        }
    }
}

function sendAiMessage() {
    const input = document.getElementById('ai-chat-input');
    const message = input?.value?.trim();
    if (!message) return;
    appendAiMessage('user', message);
    input.value = '';
    const button = document.getElementById('send-ai-chat');
    if (button) button.disabled = true;
    fetchApi('/api/ai-chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message })
    }).then(data => {
        appendAiMessage('assistant', data.reply || 'I will reflect on your habits and follow up soon.');
    }).catch(() => {
        appendAiMessage('assistant', 'I could not reach the AI coach right now. Try again in a moment.');
    }).finally(() => {
        if (button) button.disabled = false;
    });
}

// History toggle for insights
document.getElementById('toggle-history')?.addEventListener('click', () => {
    const history = document.getElementById('insight-history');
    const btn = document.getElementById('toggle-history');
    if (history.style.display === 'none') {
        history.style.display = 'block';
        btn.textContent = 'Hide History';
        loadInsightHistory();
    } else {
        history.style.display = 'none';
        btn.textContent = 'Show History';
    }
});

function loadInsightHistory() {
    // Load past insights from API or generate them
    const timeline = document.getElementById('history-timeline');
    if (!timeline) return;
    
    // Example historical insights (in a real app, fetch from API)
    const pastInsights = [
        { date: 'Today', text: 'Your mood has been consistently high this week!' },
        { date: '3 days ago', text: 'Study hours increased by 2h on average.' },
        { date: '1 week ago', text: 'Sleep pattern is improving steadily.' },
    ];
    
    timeline.innerHTML = pastInsights.map(item => `
        <div class="timeline-item">
            <div class="timeline-date">${item.date}</div>
            <div class="timeline-text">${item.text}</div>
        </div>
    `).join('');
}

document.getElementById('open-ai-chat')?.addEventListener('click', toggleAiChat);
document.getElementById('send-ai-chat')?.addEventListener('click', sendAiMessage);
document.getElementById('ai-chat-input')?.addEventListener('keydown', event => {
    if (event.key === 'Enter') {
        event.preventDefault();
        sendAiMessage();
    }
});

window.addEventListener('resize', () => {
    if (document.getElementById('analytics').classList.contains('active')) {
        requestAnimationFrame(() => loadAnalytics());
    }
});

setActiveSection('dashboard');
loadDashboard();
loadAnalytics();
loadInsights();
loadMetrics();
