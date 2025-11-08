import sys
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTextEdit, QLineEdit, 
                             QPushButton, QLabel)
from PyQt5.QtCore import Qt, QThread, pyqtSignal

# Worker thread to run the agent logic without freezing the GUI
class AgentWorker(QThread):
    result_ready = pyqtSignal(str)
    
    def __init__(self, agent, query):
        super().__init__()
        self.agent = agent
        self.query = query

    def run(self):
        # Run the agent's logic
        response = self.agent.process_query(self.query)
        self.result_ready.emit(response)

class AgentGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.agent = CustomAgent()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('🧠 AI Agent with PyQt5')
        self.setGeometry(300, 300, 700, 500)

        # Main Vertical Layout
        main_layout = QVBoxLayout(self)

        # --- Conversation Display Area ---
        self.output_area = QTextEdit()
        self.output_area.setReadOnly(True)
        self.output_area.setText("Agent Initialized. Type your query below.")
        main_layout.addWidget(self.output_area)

        # --- Input and Button Layout ---
        input_layout = QHBoxLayout()
        
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Ask the agent a question (e.g., 'What is the time?' or 'Fetch external data')...")
        self.input_field.returnPressed.connect(self.send_query) # Connect Enter key
        input_layout.addWidget(self.input_field)

        self.send_button = QPushButton('Send')
        self.send_button.clicked.connect(self.send_query)
        input_layout.addWidget(self.send_button)

        main_layout.addLayout(input_layout)
        
        self.setLayout(main_layout)

    def send_query(self):
        query = self.input_field.text().strip()
        if not query:
            return

        # Display user query
        self.output_area.append(f"**\n🧑 User:** {query}")
        self.input_field.clear()
        self.input_field.setDisabled(True) # Disable input while processing
        self.send_button.setDisabled(True)
        
        # Start the worker thread
        self.worker = AgentWorker(self.agent, query)
        self.worker.result_ready.connect(self.display_response)
        self.worker.start()

    def display_response(self, response):
        # Display agent's response
        self.output_area.append(f"\n**🤖 Agent:**\n{response.replace('\n', '<br>')}")
        
        # Re-enable input
        self.input_field.setDisabled(False)
        self.send_button.setDisabled(False)
        self.input_field.setFocus() # Put focus back on the input field

if __name__ == '__main__':
    app = QApplication(sys.argv)
    gui = AgentGUI()
    gui.show()
    sys.exit(app.exec_())
