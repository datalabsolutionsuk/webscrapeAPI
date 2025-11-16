// Advanced Web Scraping API - Dashboard JavaScript

const API_BASE = window.location.origin;

// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tabId = btn.dataset.tab;

        // Update buttons
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        // Update content
        document.querySelectorAll('.tab-pane').forEach(pane => pane.classList.remove('active'));
        document.getElementById(tabId).classList.add('active');

        // Load data when switching to certain tabs
        if (tabId === 'jobs') {
            loadJobs();
        } else if (tabId === 'api-keys') {
            loadApiKeys();
        }
    });
});

// Load stats on page load
loadStats();

// Quick scrape form
document.getElementById('scrapeForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const url = document.getElementById('url').value;
    const scraperType = document.getElementById('scraperType').value;
    const apiKey = document.getElementById('apiKey').value;
    const extractImages = document.getElementById('extractImages').checked;
    const extractLinks = document.getElementById('extractLinks').checked;

    const resultContainer = document.getElementById('scrapeResult');
    const resultData = document.getElementById('resultData');

    resultData.textContent = 'Loading...';
    resultContainer.style.display = 'block';

    try {
        const headers = {
            'Content-Type': 'application/json'
        };

        if (apiKey) {
            headers['X-API-Key'] = apiKey;
        }

        const response = await fetch(`${API_BASE}/api/scrape`, {
            method: 'POST',
            headers: headers,
            body: JSON.stringify({
                url: url,
                scraper_type: scraperType,
                extract_images: extractImages,
                extract_links: extractLinks
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Scraping failed');
        }

        // Poll for job completion
        if (data.job_id) {
            pollJobStatus(data.job_id, apiKey);
        }
    } catch (error) {
        resultData.textContent = `Error: ${error.message}`;
    }
});

// Poll job status
async function pollJobStatus(jobId, apiKey) {
    const resultData = document.getElementById('resultData');
    const maxAttempts = 60; // 60 seconds
    let attempts = 0;

    const poll = async () => {
        try {
            const headers = {};
            if (apiKey) {
                headers['X-API-Key'] = apiKey;
            }

            const response = await fetch(`${API_BASE}/api/jobs/${jobId}`, { headers });
            const job = await response.json();

            if (job.status === 'completed') {
                resultData.textContent = JSON.stringify(job.data, null, 2);
                window.currentJobResult = job.data;
            } else if (job.status === 'failed') {
                resultData.textContent = `Error: ${job.error_message}`;
            } else if (attempts < maxAttempts) {
                attempts++;
                resultData.textContent = `Processing... (${job.status})`;
                setTimeout(poll, 1000);
            } else {
                resultData.textContent = 'Timeout: Job is taking too long';
            }
        } catch (error) {
            resultData.textContent = `Error: ${error.message}`;
        }
    };

    poll();
}

// Copy result
function copyResult() {
    const resultData = document.getElementById('resultData').textContent;
    navigator.clipboard.writeText(resultData).then(() => {
        showNotification('Copied to clipboard!');
    });
}

// Download result
function downloadResult() {
    const resultData = document.getElementById('resultData').textContent;
    const blob = new Blob([resultData], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `scrape-result-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
}

// Load stats
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/stats`);
        const stats = await response.json();

        document.getElementById('totalJobs').textContent = stats.jobs.total;
        document.getElementById('completedJobs').textContent = stats.jobs.completed;
        document.getElementById('apiKeys').textContent = stats.api_keys.active;
    } catch (error) {
        console.error('Failed to load stats:', error);
    }
}

// Load jobs
async function loadJobs() {
    const tbody = document.getElementById('jobsTableBody');
    tbody.innerHTML = '<tr><td colspan="6" class="text-center">Loading...</td></tr>';

    try {
        const response = await fetch(`${API_BASE}/api/jobs?limit=20`);
        const jobs = await response.json();

        if (jobs.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center">No jobs found</td></tr>';
            return;
        }

        tbody.innerHTML = jobs.map(job => `
            <tr>
                <td><code>${job.job_id.substring(0, 8)}...</code></td>
                <td><a href="${job.url}" target="_blank">${truncateUrl(job.url)}</a></td>
                <td><span class="status-badge status-${job.status}">${job.status}</span></td>
                <td>${formatDate(job.created_at)}</td>
                <td>${job.duration_seconds ? job.duration_seconds + 's' : '-'}</td>
                <td>
                    <button class="btn btn-sm" onclick="viewJob('${job.job_id}')">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="deleteJob('${job.job_id}')">
                        <i class="fas fa-trash"></i>
                    </button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        tbody.innerHTML = `<tr><td colspan="6" class="text-center">Error: ${error.message}</td></tr>`;
    }
}

// View job
async function viewJob(jobId) {
    try {
        const response = await fetch(`${API_BASE}/api/jobs/${jobId}`);
        const job = await response.json();

        const resultData = document.getElementById('resultData');
        const resultContainer = document.getElementById('scrapeResult');

        resultData.textContent = JSON.stringify(job, null, 2);
        resultContainer.style.display = 'block';
        window.currentJobResult = job;

        // Switch to scrape tab
        document.querySelector('[data-tab="scrape"]').click();

        // Scroll to results
        resultContainer.scrollIntoView({ behavior: 'smooth' });
    } catch (error) {
        alert(`Failed to load job: ${error.message}`);
    }
}

// Delete job
async function deleteJob(jobId) {
    if (!confirm('Are you sure you want to delete this job?')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/api/jobs/${jobId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            showNotification('Job deleted successfully');
            loadJobs();
            loadStats();
        } else {
            throw new Error('Failed to delete job');
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

// Create API key form
document.getElementById('createKeyForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const name = document.getElementById('keyName').value;
    const description = document.getElementById('keyDescription').value;
    const rateLimitMin = parseInt(document.getElementById('rateLimitMin').value);
    const rateLimitHour = parseInt(document.getElementById('rateLimitHour').value);

    try {
        const response = await fetch(`${API_BASE}/api/auth/keys`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                name,
                description,
                rate_limit_per_minute: rateLimitMin,
                rate_limit_per_hour: rateLimitHour
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Failed to create API key');
        }

        // Show the new key
        document.getElementById('newKeyValue').textContent = data.key;
        document.getElementById('newKeyDisplay').style.display = 'block';

        // Reset form
        e.target.reset();

        // Reload keys list
        loadApiKeys();
        loadStats();

        showNotification('API key created successfully!');
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
});

// Copy new API key
function copyNewKey() {
    const key = document.getElementById('newKeyValue').textContent;
    navigator.clipboard.writeText(key).then(() => {
        showNotification('API key copied to clipboard!');
    });
}

// Load API keys (note: this will show hashed keys, not the actual keys)
async function loadApiKeys() {
    const container = document.getElementById('keysListContent');
    container.innerHTML = '<div class="spinner"></div>';

    try {
        // Note: This endpoint requires authentication
        // For demo purposes, we'll show a message
        container.innerHTML = '<p>API key listing requires authentication. Use the API directly to manage keys with an existing key.</p>';

        // If you have an API key, you can uncomment this:
        /*
        const response = await fetch(`${API_BASE}/api/auth/keys`, {
            headers: {
                'X-API-Key': 'your-api-key-here'
            }
        });
        const keys = await response.json();

        if (keys.length === 0) {
            container.innerHTML = '<p>No API keys found.</p>';
            return;
        }

        container.innerHTML = keys.map(key => `
            <div class="key-item">
                <div class="key-info">
                    <h4>${key.name}</h4>
                    <p>${key.description || 'No description'}</p>
                    <p>Created: ${formatDate(key.created_at)}</p>
                    <p>Rate limits: ${key.rate_limit_per_minute}/min, ${key.rate_limit_per_hour}/hour</p>
                </div>
                <div class="key-actions">
                    <button class="btn btn-sm btn-danger" onclick="deleteApiKey(${key.id})">
                        <i class="fas fa-trash"></i> Delete
                    </button>
                </div>
            </div>
        `).join('');
        */
    } catch (error) {
        container.innerHTML = `<p>Error: ${error.message}</p>`;
    }
}

// Helper functions
function truncateUrl(url, maxLength = 50) {
    if (url.length <= maxLength) return url;
    return url.substring(0, maxLength) + '...';
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

function showNotification(message) {
    // Simple notification (you can enhance this)
    const notification = document.createElement('div');
    notification.className = 'alert alert-success';
    notification.textContent = message;
    notification.style.position = 'fixed';
    notification.style.top = '20px';
    notification.style.right = '20px';
    notification.style.zIndex = '9999';
    notification.style.minWidth = '250px';

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Refresh stats every 30 seconds
setInterval(loadStats, 30000);
