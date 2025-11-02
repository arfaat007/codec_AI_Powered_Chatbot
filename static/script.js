$(document).ready(function() {
    // Generate a random user ID
    const userId = 'user_' + Math.random().toString(36).substr(2, 9);
    
    // Function to add a message to the chat
    function addMessage(message, isUser = false) {
        const messagesContainer = $('#chat-messages');
        const messageClass = isUser ? 'user-message' : 'bot-message';
        // Use a simple time format if moment is not available
        const messageTime = typeof moment !== 'undefined' ? moment().format('HH:mm') : new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
        
        const messageElement = $(`
            <div class="message ${messageClass}">
                <div class="message-content">${message}</div>
                <div class="message-time">${messageTime}</div>
            </div>
        `);
        
        messagesContainer.append(messageElement);
        messagesContainer.scrollTop(messagesContainer[0].scrollHeight);
    }
    
    // Function to send a message to the chatbot
    function sendMessage() {
        const userInput = $('#user-input');
        const message = userInput.val().trim();
        
        if (message === '') return;
        
        // Add user message to chat
        addMessage(message, true);
        userInput.val('');
        
        // Disable input and button while processing
        userInput.prop('disabled', true);
        $('#send-button').prop('disabled', true);
        
        // Send message to backend
        $.ajax({
            url: '/chat',
            method: 'POST',
            contentType: 'application/json',
            data: JSON.stringify({
                message: message,
                user_id: userId
            }),
            success: function(response) {
                // Add bot response to chat
                addMessage(response.bot_response);
            },
            error: function(xhr, status, error) {
                console.error('Error:', error);
                addMessage('Sorry, I encountered an error. Please try again.');
            },
            complete: function() {
                // Re-enable input and button
                userInput.prop('disabled', false);
                $('#send-button').prop('disabled', false);
                userInput.focus();
            }
        });
    }
    
    // Event listeners
    $('#send-button').click(sendMessage);
    
    $('#user-input').keypress(function(e) {
        if (e.which === 13) {  // Enter key
            sendMessage();
        }
    });
    
    $('#clear-chat').click(function() {
        $('#chat-messages').empty();
        addMessage('Hello! I\'m your AI assistant. How can I help you today?');
    });
    
    // Load FAQs
    function loadFAQs() {
        $.get('/faqs', function(data) {
            const faqContainer = $('#faq-container');
            faqContainer.empty();
            
            Object.keys(data).forEach(function(category) {
                const categoryElement = $(`
                    <div class="faq-category">
                        <h3>${category}</h3>
                    </div>
                `);
                
                const faqList = $('<div class="faq-list"></div>');
                
                data[category].forEach(function(faq) {
                    const faqElement = $(`
                        <div class="faq-item" data-question="${faq.question}">
                            <div class="faq-question">${faq.question}</div>
                            <div class="faq-answer">${faq.answer}</div>
                        </div>
                    `);
                    
                    faqElement.click(function() {
                        $(this).toggleClass('active');
                        // Also send the question to the chat
                        $('#user-input').val(faq.question);
                        sendMessage();
                    });
                    
                    faqList.append(faqElement);
                });
                
                categoryElement.append(faqList);
                faqContainer.append(categoryElement);
            });
        }).fail(function() {
            $('#faq-container').html('<p>Failed to load FAQs. Please try again later.</p>');
        });
    }
    
    // Initialize
    loadFAQs();
    
    // Focus on input field
    $('#user-input').focus();
});