document.addEventListener('DOMContentLoaded', () => {
    const regulationsList = document.getElementById('regulations-list');
    const topicsList = document.getElementById('topics-list');
    const selectedTopicTitle = document.getElementById('selected-topic-title');
    const regulationsContent = document.getElementById('regulations-content');

    let currentRegulationData = null;

    regulationsList.addEventListener('click', async (event) => {
        event.preventDefault();
        const target = event.target;

        if (target.tagName === 'A') {
            const regulation = target.dataset.regulation;
            if (regulation) {
                await loadRegulation(regulation);
            }
        }
    });

    topicsList.addEventListener('click', (event) => {
        event.preventDefault();
        const target = event.target;

        if (target.tagName === 'A') {
            const topic = target.dataset.topic;
            if (topic && currentRegulationData) {
                displayTopicContent(topic);
            }
        }
    });

    async function loadRegulation(regulation) {
        try {
            const response = await fetch(`../../regulatory_documents/${regulation}.json`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            currentRegulationData = await response.json();
            populateTopics(currentRegulationData);
            selectedTopicTitle.textContent = `APS ${regulation.split('_')[1]}`;
            regulationsContent.innerHTML = '<p>Select a topic to view its content.</p>';
        } catch (error) {
            console.error('Error loading regulation data:', error);
            selectedTopicTitle.textContent = 'Error';
            regulationsContent.innerHTML = '<p>Could not load regulation data.</p>';
        }
    }

    function populateTopics(data) {
        topicsList.innerHTML = '';
        for (const topic in data) {
            const listItem = document.createElement('li');
            const link = document.createElement('a');
            link.href = '#';
            link.dataset.topic = topic;
            link.textContent = topic;
            listItem.appendChild(link);
            topicsList.appendChild(listItem);
        }
    }

    function displayTopicContent(topic) {
        selectedTopicTitle.textContent = topic;
        regulationsContent.innerHTML = `<pre>${currentRegulationData[topic]}</pre>`;
    }
});