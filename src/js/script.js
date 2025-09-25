document.addEventListener('DOMContentLoaded', () => {
    const topicsList = document.getElementById('topics-list');
    const regulationsContent = document.getElementById('regulations-content');
    const selectedTopicTitle = document.getElementById('selected-topic-title');

    fetch('../../regulations/topic_index.json')
        .then(response => response.json())
        .then(data => {
            const topics = Object.keys(data);
            topics.forEach(topic => {
                const listItem = document.createElement('li');
                listItem.textContent = topic;
                listItem.addEventListener('click', () => {
                    // Remove active class from all topics
                    document.querySelectorAll('#topics-list li').forEach(item => {
                        item.classList.remove('active');
                    });
                    // Add active class to the clicked topic
                    listItem.classList.add('active');

                    displayRegulations(topic, data[topic]);
                });
                topicsList.appendChild(listItem);
            });
        })
        .catch(error => {
            console.error('Error fetching topic index:', error);
            regulationsContent.innerHTML = '<p>Error loading topics. Please try again later.</p>';
        });

    function displayRegulations(topic, paragraphs) {
        selectedTopicTitle.textContent = topic;
        regulationsContent.innerHTML = '';

        if (paragraphs.length === 0) {
            regulationsContent.innerHTML = '<p>No regulations found for this topic.</p>';
            return;
        }

        paragraphs.forEach(p => {
            const paragraphElement = document.createElement('div');
            paragraphElement.classList.add('paragraph');

            const citationElement = document.createElement('span');
            citationElement.classList.add('citation');
            citationElement.textContent = `${p.regulation}, ${p.attachment}, Para ${p.paragraph}`;

            const textElement = document.createElement('p');
            textElement.classList.add('text');
            textElement.textContent = p.text;

            paragraphElement.appendChild(citationElement);
            paragraphElement.appendChild(textElement);
            regulationsContent.appendChild(paragraphElement);
        });
    }

    const loanAmountInput = document.getElementById('loan-amount');
    const propertyValueInput = document.getElementById('property-value');
    const calculateLvrButton = document.getElementById('calculate-lvr');
    const lvrResult = document.getElementById('lvr-result');

    calculateLvrButton.addEventListener('click', () => {
        const loanAmount = parseFloat(loanAmountInput.value);
        const propertyValue = parseFloat(propertyValueInput.value);

        if (isNaN(loanAmount) || isNaN(propertyValue) || loanAmount <= 0 || propertyValue <= 0) {
            lvrResult.textContent = 'Please enter valid positive numbers for both fields.';
            lvrResult.style.color = 'red';
            return;
        }

        const lvr = (loanAmount / propertyValue) * 100;
        lvrResult.textContent = `LVR: ${lvr.toFixed(2)}%`;
        lvrResult.style.color = '#333';

        displayLvrGuidance(lvr);
    });

    function displayLvrGuidance(lvr) {
        const guidanceContainer = document.getElementById('lvr-guidance') || createGuidanceContainer();

        if (lvr > 80) {
            guidanceContainer.innerHTML = `
                <p class="warning">
                    <strong>Warning:</strong> An LVR above 80% is considered high and may require Lenders' Mortgage Insurance (LMI).
                </p>
                <p>
                    <strong>Reference:</strong> APS 112, Attachment A, Table 1 outlines the risk weights for residential property exposures with an LVR greater than 80%.
                </p>
            `;
            guidanceContainer.style.display = 'block';
        } else {
            guidanceContainer.style.display = 'none';
        }
    }

    function createGuidanceContainer() {
        const container = document.createElement('div');
        container.id = 'lvr-guidance';
        container.classList.add('guidance-container');
        lvrResult.insertAdjacentElement('afterend', container);
        return container;
    }
});
