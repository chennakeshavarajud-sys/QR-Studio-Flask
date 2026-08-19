\# 🚀 QR Studio Flask 



> A smart and dynamic QR code platform built with Python and Flask.



\## 📝 Description



QR Studio Flask is a modern QR code generation and management platform designed to go beyond traditional QR generators. It supports multiple QR types, QR history, dynamic QR identities, editable destinations, and smart QR management.



The goal is to make QR codes more flexible, manageable, and intelligent.



\---



\## ✨ Features



\- 🔳 Generate multiple types of QR codes

\- 🌐 Website / URL QR codes

\- 📝 Text QR codes

\- 📧 Email QR codes

\- 📱 Phone QR codes

\- 📶 Wi-Fi QR codes

\- 💬 SMS QR codes

\- 🟢 WhatsApp QR codes

\- 👤 Contact / vCard QR codes

\- 💾 Automatic QR history

\- 🔍 Search generated QR codes

\- ⬇️ Download QR codes

\- 🗑️ Delete individual QR codes

\- 🧹 Clear QR history

\- ⚡ Dynamic QR functionality

\- 🆔 Unique QR Identity for dynamic codes

\- 🔄 Change destination without regenerating the QR

\- ⏸️ Activate / pause dynamic QR codes

\- 📊 QR scan tracking and analytics

\- 🎨 Customizable QR codes

\- 📱 Responsive interface

\- 🗄️ SQLite database

\- 🚀 Flask-based backend



\---



\## 🛠️ Technologies Used



\### Backend

\- 🐍 Python

\- 🌶️ Flask



\### Frontend

\- 🌐 HTML5

\- 🎨 CSS3

\- ⚡ JavaScript



\### Database

\- 🗄️ SQLite



\### QR Generation

\- 📦 Python QR Code Library



\### Development

\- 💻 Visual Studio Code

\- 🔧 Git

\- 🐙 GitHub



\---



\## 📁 Project Structure



```text

QR-Studio-Flask/

│

├── app.py

├── requirements.txt

├── README.md

│

├── database/

│   ├── \_\_init\_\_.py

│   ├── database.py

│   |---

│

├── utils/

│   ├── \_\_init\_\_.py

│   └── qr\_generator.py

│

├── templates/

│   ├── base.html

│   ├── index.html

│   ├── history.html

│   └── about.html

│

└── static/

&#x20;   └── generated\_qr/

&#x20;       └── \*.png



Main Files



File	Purpose



app.py	Main- Flask application and routes

database.py- SQLite database operations

qr\_generator.py- QR code generation logic

base.html- Common layout, CSS and JavaScript

index.html- QR generation interface

history.html- Generated QR history

about.html- Project information

requirements.txt- Python dependencies







\---



⚙️ Installation



1\. Clone the repository



git clone https://github.com/chennakeshavarajud-sys/QR-Studio-Flask.git



2\. Open the project



cd QR-Studio-Flask 



3\. Create a virtual environment



Windows:



python -m venv venv



4\. Activate the virtual environment



Windows:



venv\\Scripts\\activate



Linux / macOS:



source venv/bin/activate



5\. Install dependencies



pip install -r requirements.txt





\---



▶️ How to Run



Start the Flask application:



python app.py



You should see something similar to:



Running on http://127.0.0.1:5000



Open your browser and visit:



http://127.0.0.1:5000





\---



📸 Screenshots



🏠 QR Generator



Add your generator screenshot here:



!\[QR Nexus Generator](screenshots/generator.png)



🕘 QR History



!\[QR Nexus History](screenshots/history.png)



⚡ Dynamic QR



!\[Dynamic QR](screenshots/dynamic-qr.png)



> Create a screenshots folder in the project and place your screenshots inside it.









\---



🔄 How Dynamic QR Works



Unlike a traditional QR code that directly stores a destination:



QR

&#x20;↓

https://example.com



QR Nexus uses a unique QR Identity:



QR

&#x20;↓

QR Identity

&#x20;↓

Flask Server

&#x20;↓

Database

&#x20;↓

Current Destination

&#x20;↓

Redirect



For example:



QR-7F29KX

&#x20;    ↓

https://your-domain.com/r/QR-7F29KX

&#x20;    ↓

https://example.com



The destination can be changed without generating a new QR image.





\---



🗄️ Database



SQLite to store QR information such as:



QR Identity



QR type



Label



Destination/content



Generated filename



Creation time



QR status



Scan count





The database is created automatically when the application starts.





\---



🔐 Future Enhancements



Planned improvements include:



👤 User authentication



🔑 Role-based access



📊 Advanced analytics dashboard



📈 Scan statistics



🌍 Location-based analytics



📱 Device-based smart redirects



⏰ QR expiration



📅 Scheduled destinations



🎨 Advanced QR customization



🖼️ Logo integration



☁️ Cloud deployment



🔗 Public QR management links







\---



👨‍💻 Author



Chenna Keshava Raju 



Computer Science / Computer Engineering Student



Passionate about:



🐍 Python



🌐 Web Development



🤖 AI \& Generative AI



💡 Innovative Projects





Connect with me



GitHub: https://github.com/chennakeshavarajud-sys



LinkedIn: https://www.linkedin.com/in/chenna-keshava-raju-dasharadha-b0737a428/







\---



⭐ Support



If you find QR Studio Flask useful or interesting, consider giving the repository a ⭐ on GitHub.





\---



📄 License



This project is created for educational and portfolio purposes.



\### One important change before pushing



Since your project is still being developed, I recommend changing the \*\*Features\*\* section so that features you haven't implemented yet are clearly marked as planned rather than claiming they're already available.



For example:



```markdown

\### 🚧 Coming Soon



\- ⚡ Dynamic QR

\- 🆔 QR Identity

\- 📊 Scan analytics

\- ⏰ QR expiration

\- 📱 Smart redirects

