import sys
import base64
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtWidgets import (QApplication,
                             QMainWindow,
                             QLabel,
                             QWidget,
                             QVBoxLayout,
                             QHBoxLayout,
                             QGridLayout,
                             QPushButton,
                             QRadioButton,
                             QButtonGroup,
                             QLineEdit,
                             QPushButton,
                             QTextEdit,
                             QSizePolicy,
                             QScrollArea,
                             QListWidget,
                             QListWidgetItem, 
                             QFileDialog,
                             QToolBar,
                             QMessageBox
                             )

from PyQt6.QtGui import (QIcon,
                         QAction,
                         QTextCursor,
                         QTextDocumentWriter,
                         QImage,
                         QFont,
                         QTextImageFormat,
                         QTextDocument,
                         QPixmap)
import os
#from PyQt6.QtGui import QFont
#from PyQt6.QtCore import Qt
#from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import (Qt, QRect, QBuffer, QUrl)
#from PyQt6.QtGui import QTextCursor, QTextDocumentWriter, QImage
#from PyQt6.QtCore import QBuffer
#from PyQt6.QtGui import QTextImageFormat
#from header_stack import HeaderStack

#from database import HolyBase

#from note_stack import NoteStack
from PyQt6.QtCore import Qt, QObject, QEvent

import hashlib
import datetime
import time
from PyQt6.QtGui import QTextOption

import sqlite3
from encryption import encrypt_to_bytes, decrypt_from_bytes

class HolyBase:
    def __init__(self, db_path):
        self.db_path = db_path
        self._bootstrap()
        self.position = 0

    def _bootstrap(self):
        create_new = not os.path.exists(self.db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()

        if create_new:
            self.cursor.execute("""
                CREATE TABLE headers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    header TEXT NOT NULL,
                    note_id TEXT NOT NULL UNIQUE
                )
            """)

            self.cursor.execute("""
                CREATE TABLE notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    note_id TEXT NOT NULL UNIQUE,
                    note_blob BLOB NOT NULL
                )
            """)

            self.conn.commit()



    def add_header(self, header, note_id):
        # Insert-or-update upsert workflow
        self.cursor.execute(
            """
            INSERT INTO headers (header, note_id)
            VALUES (?, ?)
            ON CONFLICT(note_id)
            DO UPDATE SET header = excluded.header
            """,
            (header, note_id)
        )
        self.conn.commit()

    def reset(self):
        self.position = 0

    def get_next(self, stack):
        self.cursor.execute(
            "SELECT header, note_id FROM headers ORDER BY id LIMIT ? OFFSET ?",
            (stack, self.position)
        )
        batch = self.cursor.fetchall()
        self.position += len(batch)
        return batch
    
    def delete_header(self, note_id: str):
        try:
            self.cursor.execute(
                "DELETE FROM headers WHERE note_id = ?",
                (note_id,)
            )
            self.conn.commit()
            print(f"Header with note_id {note_id} has been deleted successfully.")
        except Exception as e:
            print(f"Error deleting header: {e}")
    def reset(self):
        self.position = 0

    def search_by_header(self, search_term):
        search_term = f"%{search_term}%"  # Make the search case-insensitive
        self.cursor.execute(
            "SELECT header, note_id FROM headers WHERE header LIKE ?",
            (search_term,)
        )
        return self.cursor.fetchall()



    

    def _to_bin(self, text):
        return text.encode("utf-8")

    def _from_bin(self, blob):
        try:
            return blob.decode("utf-8")
        except UnicodeDecodeError:
            return blob.decode("latin1")

    def add_note(self, note_id, text):
        binary_data = self._to_bin(text)
        self.cursor.execute(
            """
            INSERT INTO notes (note_id, note_blob)
            VALUES (?, ?)
            ON CONFLICT(note_id)
            DO UPDATE SET note_blob = excluded.note_blob
            """,
            (note_id, binary_data)
        )
        self.conn.commit()

    def get_note(self, note_id):
        self.cursor.execute(
            "SELECT note_blob FROM notes WHERE note_id = ?",
            (note_id,)
        )
        row = self.cursor.fetchone()
        if row:
            return str(self._from_bin(row[0]))
        return None


    def add_note_secure(self, note_id: str, text: str, password: str):
        encrypted_blob = encrypt_to_bytes(text, password)
        self.cursor.execute(
            """
            INSERT INTO notes (note_id, note_blob)
            VALUES (?, ?)
            ON CONFLICT(note_id)
            DO UPDATE SET note_blob = excluded.note_blob
            """,
            (note_id, encrypted_blob)
        )
        self.conn.commit()
        print(f"Note with ID {note_id} has been added/updated securely.")


    def get_note_decrypt(self, note_id: str, password: str):
        try:
            self.cursor.execute(
                "SELECT note_blob FROM notes WHERE note_id = ?",
                (note_id,)
            )
            row = self.cursor.fetchone()
            if row:
                try:
                    return decrypt_from_bytes(bytes(row[0]), password)
                except ValueError as e:
                    if "Padding is incorrect" in str(e):
                        print(f"Decryption failed due to incorrect padding: {e}")
                        return str(note_id)
                    raise
                except Exception as e:
                    print(f"An error occurred while decrypting: {e}")
                    return str(note_id)
            return None
        except Exception as db_err:
            print("Note retrieval pipeline failure:", db_err)
            return str(note_id)
        
    def delete_note(self, note_id: str, password: str):
        # First, try to decrypt the note using get_note_decrypt
        decrypted_note = self.get_note_decrypt(note_id, password)
        print("Decrypted::  ", decrypted_note)
        
        # If the note can't be decrypted, do nothing and print a message
        if decrypted_note == note_id:
            print("Cannot delete the note")
            return "failed"

        # If the note is decrypted successfully, proceed to delete it
        try:
            self.cursor.execute(
                "DELETE FROM notes WHERE note_id = ?",
                (note_id,)
            )
            self.conn.commit()
            print(f"Note with ID {note_id} has been deleted successfully.")
            return note_id
        except Exception as e:
            print(f"Error deleting note: {e}")
            return note_id



stack = HolyBase("holybase.db")
#  = HeaderStack("headers.db") # *&*

def sha256_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()

class WheelForwarder(QObject):
    def eventFilter(self, obj, event):
        # Intercept wheel events to allow scrolling in read-only mode
        if event.type() == QEvent.Type.Wheel:
            return False  # Don't block the wheel event, let it propagate
        return super().eventFilter(obj, event)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setStyleSheet("QMainWindow { background-color: black; }")
        #print("did it get deleted",stack.get_note("4988b34867705e9e6af4e94faff43eefb320e501370e28b41a663c1acd54fb8a"))
        self.error = ""
        self.times = 0
        self.key_variable = ""
        self.str_pos = 0
        self.show_k = ""
        self.the_item = ""
        self.pair = []
        self.button_memory = []
        self.selected_value = None
        start = 0x13000
        end = 0x1342E
        self.characters = [chr(cp) for cp in range(start, end + 1)]
        #self.results = []

        screen_geometry = QApplication.primaryScreen().availableGeometry()
        

        
        window_width = self.width()
        window_height = self.height()
        x = (screen_geometry.width() - window_width) // 2
        y = (screen_geometry.height() - window_height) // 2
        
        avg_x = 850
        avg_y = 700

        min_x = 640
        min_y = 480
        #RIP Terry

        self.setWindowTitle("Священная книга")
        self.setGeometry(x, y, avg_x, avg_y)

        self.text_box = QTextEdit(self)
        self.text_box.setAcceptRichText(True)
        
        self.setMinimumSize(min_x, min_y)

        self.line_edit = QLineEdit(self)
        #self.line_edit.textChanged.connect(self.reset_listWidget)
        self.line_key = QLineEdit(self)
        

        self.line_key.setStyleSheet("""
            font-size: 34px;
            padding-top: 3px;
            padding-bottom: 9px;
            background-color: black;
            color: #00FF00;
                                    
                       
            
        """)
        



        self.line_search = QLineEdit(self)
        

        self.button_1 = QPushButton("+ Заметка", self)
        self.button_1.setStyleSheet(
            """
                QPushButton{
                    background-color: black;
                    color: green;
                }
                QPushButton:hover{
                    
                    color: lightgreen;
                
                }
                QPushButton:enabled{
                    border: 2px solid #00FFFF; 
                    border-radius: 5px;
                    padding: 5px;
                }

                """

        )
        self.button_2 = QPushButton("Повт.", self)
        self.button_2.setStyleSheet(
            """
                QPushButton{
                    background-color: black;
                    color: green;
                }
                QPushButton:hover{
                    
                    color: #00FFFF;
                
                }
                QPushButton:enabled{
                    border: 2px solid #00FFFF; 
                    border-radius: 5px;
                    padding: 5px;
                }

                """

        )
        
        self.button_3 = QPushButton("Запри", self)
        self.button_3.setStyleSheet(
            """
                QPushButton{
                    background-color: black;
                    color: green;
                }
                QPushButton:hover{
                    
                    color: #00FFFF;
                
                }
                QPushButton:enabled{
                    border: 2px solid #00FFFF; 
                    border-radius: 5px;
                    padding: 5px;
                }

                """

        )
        
        #self.button_3.clicked.connect(self.deactivate_editor)

        self.button_4 = QPushButton("✎", self)
        self.button_4.setStyleSheet(
            """
                QPushButton{
                    background-color: black;
                    color: green;
                }
                QPushButton:hover{
                    
                    color: #00FFFF;
                
                }
                QPushButton:enabled{
                    border: 2px solid #00FFFF; 
                    border-radius: 5px;
                    padding: 5px;
                }

                """

        )

        #self.label_header = QLabel("Идентификатор", self)

        self.button_5 = QPushButton("-Удалить", self)
        self.button_5.setStyleSheet(
            """
                QPushButton{
                    background-color: black;
                    color: green;
                }
                QPushButton:hover{
                    
                    color: red;
                
                }
                QPushButton:enabled{
                    border: 2px solid #00FFFF; 
                    border-radius: 5px;
                    padding: 5px;
                }

                """

        )

        self.button_6 = QPushButton("📁", self)
        self.smaller_btn = QPushButton("🔍")
        self.bigger_btn = QPushButton("🔎")
        self.button_6.setEnabled(True)
        #self.button_6.hide()
        self.button_6.setStyleSheet(
            """
                QPushButton{
                    font-size: 12px;
                    padding: 0px 0px;
                    background-color: black;
 
                }
                QPushButton:hover{
                    
                    background-color: #0328fc;
                
                }
                

                """
        )
        self.smaller_btn.setStyleSheet(
            """
                QPushButton{
                    font-size: 12px;
                    padding: 0px 0px;
                    background-color: black;
 
                }
                QPushButton:hover{
                    
                    background-color: #0328fc;
                
                }
                

                """
        )

        self.bigger_btn.setStyleSheet(
            """
                QPushButton{
                    font-size: 12px;
                    padding: 0px 0px;
                    background-color: black;
 
                }
                QPushButton:hover{
                    
                    background-color: #0328fc;
                
                }
                

                """
        )
        

        
        

        self.track_A = ["𓀿", "𓁀"]
        self.track_B = ["𓀄", "𓀅"]
        self.track_C = ["𓁜", "𓁝"]
        self.track_D = ["𓇼", "𓇽"]

        self.index_A = 0
        self.index_B = 0
        self.index_C = 0
        self.index_D = 0

        self.label_A = QLabel(self.track_A[self.index_A], self)
        self.label_B = QLabel(self.track_B[self.index_B], self)
        self.label_C = QLabel(self.track_C[self.index_C], self)
        self.label_D = QLabel(self.track_D[self.index_D], self)

        self.color_B = "red"


        self.label_A.setStyleSheet("font-size: 40px; color:#7FFF00")
        #self.label_B.setStyleSheet(f"font-size: 40px; color: {self.color_B};")
        self.label_C.setStyleSheet("font-size: 40px; color: #04D9FF;")
        self.label_D.setStyleSheet("font-size: 35px; color:#ffe700")

        
        self.toggle_button = QPushButton("⌨", self)
        self.toggle_button.setStyleSheet("""
            QPushButton{
                font-size: 40px;
                padding: 0px 0px;
                background-color: black;
                color: green;
                        }
            QPushButton:hover{
                color:#00FFFF;
            }
            
            """)
        
        




        self.function1 = QRadioButton("А", self)
        self.function2 = QRadioButton("Б", self)
        self.function3 = QRadioButton("В", self)
        
        self.function1.setEnabled(False)
        self.function2.setEnabled(False)
        self.function3.setEnabled(False)

        

        self.list_func1 = QRadioButton("И", self)
        
        self.list_func2 = QRadioButton("С", self)

        

        self.button_group1 = QButtonGroup(self)     
        self.button_group2 = QButtonGroup(self)

        self.wheel_filter = WheelForwarder()




        self.line_edit.setPlaceholderText("Заголовок...")
        self.line_key.setPlaceholderText("Ключ...")

        


        self.active_trigger = None  # will be "btn1" or "btn4"

        self.initUI()
        
        self.action()

        
        
    def action(self):
        #1 -> + Заметка
        self.button_1.clicked.connect(self.pressed_1)
        #2 -> Повт.
        self.button_2.clicked.connect(self.pressed_2)
        #3 -> Запри
        self.button_3.clicked.connect(self.pressed_3)
        #4 -> ✎
        self.button_4.clicked.connect(self.pressed_4)
        #5 -> -Удалить
        self.button_5.clicked.connect(self.pressed_5)

        self.button_6.clicked.connect(self.insert_image)

        


        self.text_box.cursorPositionChanged.connect(self.update_current_word)
        self.text_box.textChanged.connect(self.box_is_edited)

        self.line_key.textChanged.connect(self.current_key)
        self.line_key.cursorPositionChanged.connect(self.key_position)

        self.line_search.setPlaceholderText('Search headers...')
        self.line_search.textChanged.connect(self.on_search_text_changed)
        self.line_edit.textChanged.connect(self.on_search_text_changed)

        self.toggle_button.raise_()
        self.toggle_button.clicked.connect(self.toggle_text_box)

        self.smaller_btn.clicked.connect(
        lambda: self.resize_image_at_cursor(-1)
        )
        self.bigger_btn.clicked.connect(
        lambda: self.resize_image_at_cursor(+1)
        )

        
        

        


        # connect list events
        self.list_widget.itemSelectionChanged.connect(self.on_item_selected)
        self.list_widget.itemClicked.connect(self.on_item_clicked)

        self.list_widget.verticalScrollBar().valueChanged.connect(self.on_scroll)
        #self.list_dict.verticalScrollBar().valueChanged.connect(self.on_scroll)

        self.function1.toggled.connect(self.radio_button_changedv1)
        self.function2.toggled.connect(self.radio_button_changedv1)
        self.function3.toggled.connect(self.radio_button_changedv1)

        self.list_func1.toggled.connect(self.radio_button_changedv2)
        self.list_func2.toggled.connect(self.radio_button_changedv2)


    def pressed_1(self):
        self.feature_control("btn1")

    def pressed_2(self):
        self.feature_control("btn2")

    def pressed_3(self):
        self.feature_control("btn3")

    def pressed_4(self):
        self.feature_control("btn4")

    def pressed_5(self):
        self.feature_control("btn5")


    '''
    def insert_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Insert Image", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if path:
            cursor = self.text_box.textCursor()
            cursor.insertImage(path)
    '''

    def insert_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Insert Image",
            "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if not path:
            return

        image = QImage(path)
        if image.isNull():
            QMessageBox.warning(self, "Error", "Failed to load image")
            return

        # Convert image → base64
        buffer = QBuffer()
        buffer.open(QBuffer.OpenModeFlag.WriteOnly)
        image.save(buffer, "PNG")

        base64_data = base64.b64encode(buffer.data()).decode("utf-8")

        # Embed as HTML image
        html = f'''
            <img src="data:image/png;base64,{base64_data}">
        '''

        cursor = self.text_box.textCursor()
        cursor.insertHtml(html)

    
    '''
    def resize_image_at_cursor(self, text_edit, new_width):
        cursor = text_edit.textCursor()

        fmt = cursor.charFormat()
        if not fmt.isImageFormat():
            return

        img_fmt = fmt.toImageFormat()

        ratio = img_fmt.height() / img_fmt.width()
        img_fmt.setWidth(new_width)
        img_fmt.setHeight(new_width * ratio)

        cursor.setCharFormat(img_fmt)
    '''

    def resize_image_at_cursor(self, direction):
        cursor = self.text_box.textCursor()

        # Ensure we are actually targeting the image, not the space after it
        if cursor.charFormat().isImageFormat() is False:
            cursor.movePosition(QTextCursor.MoveOperation.Left)
            if cursor.charFormat().isImageFormat() is False:
                return  # not on an image, exit cleanly

        fmt = cursor.charFormat()
        img_fmt = fmt.toImageFormat()

        # Bootstrap width/height if missing (HTML-inserted images)
        w = img_fmt.width()
        h = img_fmt.height()

        if w <= 0 or h <= 0:
            name = img_fmt.name()
            doc = self.text_box.document()
            img = doc.resource(
                QTextDocument.ResourceType.ImageResource,
                QUrl(name)
            )

            if img is None:
                return

            w = img.width()
            h = img.height()

            img_fmt.setWidth(w)
            img_fmt.setHeight(h)

        # Scale direction
        scale = 1.1 if direction > 0 else 0.9

        new_w = w * scale
        new_h = h * scale

        # Optional guardrails (recommended)
        if new_w < 20 or new_h < 20:
            return

        img_fmt.setWidth(new_w)
        img_fmt.setHeight(new_h)

        cursor.setCharFormat(img_fmt)
        self.text_box.setTextCursor(cursor)

    def feature_control(self, button):
        self.update_log(f"Entered control with {button}")
        match button:
            case "btn1":
                self.active_trigger = "btn1"
                create = False
                delete = False
                edit = False
                cycle = False
                save = True

                identifier = True
                search = False
                menu = False
                key = True
                text = True
                self.function1.setEnabled(True)
                self.function2.setEnabled(True)
                self.function3.setEnabled(True)

                
                self.update_log("Activated btn1 features")

                

                
                
            case "btn2":
                if self.key_variable:




                    if self.active_trigger == "btn5":
                        self.active_trigger = "btn2"
                        self.update_log("btn5 to btn2 transition")
                        try:
                            id = stack.delete_note(self.selected_value,sha256_hash(self.key_variable))
                            self.update_log(f"btn5 returned |{str(id)}|") 
                        except:
                            self.update_log("Deletion failed")
                            return

                       
                        if id == self.selected_value:

                            
                            stack.delete_header(self.selected_value)
                            self.update_log("Deletion successful!")
                            self.line_key.clear()
                            self.feature_control("btn3")
                            self.update_log("did get deleted")
                            self.reset_listWidget()
                            return
                        else:
                            self.update_log("deletion failed without error!")
                            self.active_trigger = "btn5"
                            self.update_log("btn5 reactivated after failed deletion")
                            return









                    self.text_box.viewport().removeEventFilter(self.wheel_filter)
                    if self.active_trigger == "btn4":

                        self.active_trigger = "btn2"
                        

                        self.text_box.clear()
                        retrieved = stack.get_note_decrypt(self.selected_value, sha256_hash(self.key_variable))


                        try:
                            if self.selected_value in retrieved:
                                self.error = retrieved
                                self.update_log("decryption failed! xxx")
                                self.times = 0
                                
                                self.feature_control("btn3")
                                return
                            else:
                                self.text_box.setHtml(retrieved)

                                create = False
                                delete = False
                                edit = False
                                cycle = False
                                save = True

                                identifier = True
                                search = False
                                menu = False
                                key = True
                                text = True
                                
                        except:
                            if retrieved == None:
                                self.text_box.setPlainText("No file found.")
                                
                                self.feature_control("btn3")
                                return
                else:
                    self.D_loops = 0
                    self.timer_D = QTimer()
                    self.timer_D.timeout.connect(self.run_D_limited)
                    self.timer_D.start(350)
                    return
                        

                        

                
                

            case "btn3":

                create = True
                delete = True
                edit = True
                cycle = False
                save = False

                identifier = False
                search = True
                menu = True
                key = False
                text = False
                

                full_text = self.text_box.toPlainText()
                head = self.line_edit.text()
                note = self.selected_value
                key_hash = str(sha256_hash(self.key_variable))
                note_id = str(sha256_hash(head))

                self.update_log("A:- "+full_text)
                self.update_log("B:- "+head.strip())
                self.update_log("C:- "+key_hash.strip())
                
                if full_text.strip() and head.strip() and key_hash!=sha256_hash(""):
                    
                    if self.active_trigger == "btn1":
                        results = stack.search_by_header(head)
                        if results:
                            if results[0][0] == head:
                                self.update_log("Header already exists, updating note.")
                                retrieved = stack.get_note_decrypt(note_id, key_hash)
                                if note_id in retrieved:
                                    self.D_loops = 0
                                    self.timer_D = QTimer()
                                    self.timer_D.timeout.connect(self.run_D_limited)
                                    self.timer_D.start(350)
                                    return
                                else:
                                    self.update_log("retrieved: "+ retrieved)
                                    self.update_log("full_text: "+ full_text)
                                    temp_text = self.text_box.toHtml()
                                    self.text_box.setHtml(retrieved)
                                    
                                    #self.text_box.clear()
                                    '''
                                    self.text_box.setHtml(retrieved)
                                    time.sleep(2)
                                    self.text_box.moveCursor(QTextCursor.MoveOperation.End)
                                    self.text_box.insertHtml(temp_text)
                                    time.sleep(2) '''

                                    cursor = self.text_box.textCursor()
                                    cursor.beginEditBlock()
                                    cursor.movePosition(QTextCursor.MoveOperation.End)
                                    cursor.insertBlock()
                                    cursor.insertHtml(temp_text)
                                    cursor.endEditBlock()

                                    #updated_text = retrieved + " " + full_text
                                    self.update_log("updated_text: "+ self.text_box.toHtml())


                                    stack.add_note_secure(results[0][1], self.text_box.toHtml(), key_hash)
                                    self.line_edit.clear()
                                    self.text_box.clear()
                                    self.line_key.clear()

                        else:
                            stack.add_header(head, note_id)
                            stack.add_note_secure(note_id, self.text_box.toHtml(), key_hash)

                        self.line_edit.clear()
                        self.text_box.clear()
                        self.line_key.clear()
                        self.reset_listWidget()
                        self.times = 0

                    elif self.active_trigger == "btn2":
                        
                        stack.add_header(head, str(note))
                        stack.add_note_secure(str(note), self.text_box.toHtml(), key_hash)
                        self.reset_listWidget()

                        self.line_edit.clear()
                        self.text_box.clear()
                        self.line_key.clear()
                        self.times = 0

                    elif self.active_trigger == "btn4":

                        self.line_edit.clear()
                        self.text_box.clear()
                        self.line_key.clear()
                        self.times = 0
                    

                    

                else:
                    
                    if self.active_trigger == "btn1" and (full_text.strip() or head.strip() or key_hash!=sha256_hash("")):

                        self.D_loops = 0
                        self.timer_D = QTimer()
                        self.timer_D.timeout.connect(self.run_D_limited)
                        self.timer_D.start(350)

                        return
                    elif self.active_trigger == "btn1" and (full_text.strip() and head.strip() and key_hash!=sha256_hash("")):
                        self.line_edit.clear()
                        self.text_box.clear()
                        self.line_key.clear()
                    
                    elif self.active_trigger == "btn2":
                        print("got here too")
                        self.line_edit.clear()
                        self.text_box.clear()
                        self.line_key.clear()

                    elif full_text.strip() and head.strip() and key_hash==sha256_hash("") and self.active_trigger == "btn4":
                        self.line_edit.clear()
                        self.text_box.clear()
                        self.line_key.clear()
                        self.times = 0

                    elif self.active_trigger == None:
                        self.line_edit.clear()
                        self.text_box.clear()
                        self.line_key.clear()
                        self.times = 0
                        
                    
                
                
                
                self.active_trigger = "btn3"

                
                
            case "btn4":
                if self.selected_value == None:
                    print(self.selected_value)
                    self.C_loops = 0
                    self.timer_C = QTimer()
                    self.timer_C.timeout.connect(self.run_C_limited)
                    self.timer_C.start(350)
                    return
                else:
                    self.line_edit.setText(self.the_item)
                    retrieved = stack.get_note(self.selected_value)
                    self.text_box.setPlainText(retrieved)


                create = False
                delete = False
                edit = False
                cycle = True
                save = True

                identifier = True
                search = False
                menu = False
                key = True
                text = False

                self.active_trigger = "btn4"

                
            case "btn5":
                
                if self.selected_value == None:
                    self.C_loops = 0
                    self.timer_C = QTimer()
                    self.timer_C.timeout.connect(self.run_C_limited)
                    self.timer_C.start(350)

                    self.D_loops = 0
                    self.timer_D = QTimer()
                    self.timer_D.timeout.connect(self.run_D_limited)
                    self.timer_D.start(350)
                    return


                else:

                    self.active_trigger = "btn5"
                    
                    create = False
                    delete = False
                    edit = False
                    cycle = True
                    save = True

                    identifier = False
                    search = False
                    menu = False
                    key = True
                    text = False

     


        self.button_5.setEnabled(delete)
        self.button_4.setEnabled(edit)
        self.button_3.setEnabled(save)
        self.button_2.setEnabled(cycle)
        self.button_1.setEnabled(create)
        
        self.line_edit.setEnabled(identifier)
        self.line_search.setReadOnly(not search)
        self.list_widget.setEnabled(menu)
        self.line_key.setEnabled(key)
        self.text_box.setReadOnly(not text)
        self.button_6.setVisible(text)

        

            


            





        





        

    def initUI(self):
        

        
        self.text_box.setPlaceholderText("Пиши здесь...")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # do NOT add any layout
        # text_box and list_widget are controlled by geometry only

        self.list_widget = QListWidget()
        #self.list_dict = QListWidget()
        self.logs = QTextEdit(self)
        
        self.logs.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e; /* Pitch black background */
                color: #dcdcdc; /* Light gray text color */
                font-family: 'Courier New', Courier, monospace; /* Terminal-like font */
                font-size: 10px; /* Smaller font size */
                border: 1px solid #333; /* Subtle border for the text area */
                padding: 5px;
                line-height: 1.2; /* Slight line spacing for readability */
            }

            QTextEdit:read-only {
                background-color: #1e1e1e; /* Keep the background pitch black */
                color: #dcdcdc; /* Keep text color light gray */
            }

            QScrollBar {
                background-color: #333; /* Dark scrollbar */
                width: 8px; /* Narrow scrollbar */
            }

            QScrollBar::handle {
                background-color: #555; /* Handle color for the scrollbar */
                border-radius: 4px;
            }

            QScrollBar::add-line, QScrollBar::sub-line {
                background: none;
                border: none;
            }
        """)

        
        


        self.logs.setReadOnly(True)
        self.logs.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
        self.list_widget.setParent(central_widget)
        self.logs.setParent(central_widget)
        #self.list_dict.setParent(central_widget)
        self.text_box.setParent(central_widget)
        self.line_edit.setParent(central_widget)
        self.line_key.setParent(central_widget)
        self.line_search.setParent(central_widget)
        self.button_1.setParent(central_widget)
        self.button_2.setParent(central_widget)
        self.button_3.setParent(central_widget)
        self.button_4.setParent(central_widget)
        self.button_5.setParent(central_widget)
        self.button_6.setParent(central_widget)
        self.smaller_btn.setParent(central_widget)
        self.bigger_btn.setParent(central_widget)
        self.function1.setParent(central_widget)
        self.function2.setParent(central_widget)
        self.function3.setParent(central_widget)
        self.list_func1.setParent(central_widget)
        self.list_func2.setParent(central_widget)
        self.label_A.setParent(central_widget)
        self.label_B.setParent(central_widget)
        #self.label_header.setParent(central_widget)
        self.toggle_button.setParent(central_widget)

        self.toggle_button.raise_()  # make it clickable

        
        
        # load initial items
        self.batch_size = 20
        self.load_more_items()

        self.scroll = QScrollArea(self)
        self.scroll.setWidgetResizable(True)
        

        container = QWidget()
        self.grid = QGridLayout(container)
        container.setStyleSheet("""
                QWidget{
                    background-color: #000000;
                    
                }
            """)

        cols = 21  # number of columns in the grid
        row, col = 0, 0

        big_font = QFont()
        big_font.setPointSize(30)

        for char in self.characters:
            btn = QPushButton(char)
            btn.setFixedSize(60, 60)     # button size
            btn.setFont(big_font)
            btn.setStyleSheet(
                """
                QPushButton{
                    background-color: black;
                    color: green;
                }
                QPushButton:hover{
                    
                    color: lightgreen;
                
                }

                """
            )        # ← APPLY BIG FONT

            btn.clicked.connect(lambda _, c=char: self.add_char(c))
            self.grid.addWidget(btn, row, col)

            col += 1
            if col >= cols:
                col = 0
                row += 1

        self.scroll.setWidget(container)
        #self.button_4.clicked.connect(self.submit)

        self.button_group1.addButton(self.function1)
        self.button_group1.addButton(self.function2)
        self.button_group1.addButton(self.function3)
        

        self.button_group2.addButton(self.list_func1)
        self.button_group2.addButton(self.list_func2)

        

        
        


        # --- INITIAL DISABLE STATE ---
        self.feature_control("btn3")
        

    def on_search_text_changed(self):
        if self.active_trigger == "btn1":
            search_term = self.line_edit.text()
        else:   
            search_term = self.line_search.text()
        results = stack.search_by_header(search_term)  # Get search results

        # Clear the list before adding new items
        self.list_widget.clear()

        # Add search results to the list
        if results:
            for element in results:
                item = QListWidgetItem(f"{element[0]}")
                item.setSizeHint(QSize(200, 40))
                item.setData(Qt.ItemDataRole.UserRole, element[1])
                self.list_widget.addItem(item)

    def update_current_word(self):
        cursor = self.text_box.textCursor()

        # Expand left until non-letter
        cursor.select(cursor.SelectionType.WordUnderCursor)
        word = cursor.selectedText()
        self.update_log(word)

    def box_is_edited(self):
        self.times += 1
        self.update_log("text changed "+ str(self.times))
   

    def radio_button_changedv1(self):
        radio_button = self.sender()
        self.model = radio_button
        if radio_button.isChecked():
            self.update_log(f"{radio_button.text()} selected")
            if radio_button.text() == "В":
                #self.text_box.setAcceptRichText(True)
                #self.button_6.show()
                pass

            elif radio_button.text() == "А":
                
                self.button_6.hide()

            elif radio_button.text() == "Б":
                
                self.button_6.hide()

    def radio_button_changedv2(self):
        radio_button = self.sender()
        #print(f"{radio_button} selected!!!!!!")
        self.update_log(f"{radio_button.text()} : ({radio_button}) selected")
        if radio_button.text() == "И" and not self.list_widget.isVisible():
            self.list_widget.show()
            self.logs.hide()
            #self.list_dict.hide()
        elif radio_button.text() == "С" and self.list_widget.isVisible():
            self.list_widget.hide()
            self.logs.show()
            #self.list_dict.show()




        #self.setLayout(layout)
    def toggle_text_box(self):
        
        if self.scroll.isVisible():
            self.update_log(f"Key board hidden")
            #self.text_box.hide()
            self.scroll.hide()
        else:
            self.update_log(f"Key board visible")
            #self.text_box.show()
            self.scroll.show()
    

    def load_more_items(self):
        batch = stack.get_next(self.batch_size)
        #print(f"New color: {self.color_B}")
        #self.label_B.setStyleSheet(f"font-size: 40px; color: {self.color_B};")
        self.update_log(batch)

        if batch:
            #QTimer.singleShot(400, self.reset_label_color)
            self.label_B.setStyleSheet("font-size: 40px; color: green;")
            QTimer.singleShot(1000, lambda: self.label_B.setStyleSheet("font-size: 40px; color: red;"))
        
            
            for element in batch:
                #item_number = self.loaded_count + 1
                item = QListWidgetItem(f"{element[0]}")

                item.setSizeHint(QSize(200, 40))
                #item.setData(Qt.UserRole, element[1])
                item.setData(Qt.ItemDataRole.UserRole, element[1])

                self.list_widget.addItem(item)
                #self.loaded_count += 1

    def reset_listWidget(self):
        self.list_widget.clear()
        stack.reset()
        self.load_more_items()
            
            
    def update_log(self, message):
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        current_text = self.logs.toPlainText()
        new_text = f"{current_text}\n{message}\n>>[{current_time}]\n––––––––––––––––––––––––––––"
        self.logs.setPlainText(new_text)
        self.logs.verticalScrollBar().setValue(self.logs.verticalScrollBar().maximum())

    def erase_log(self):
        self.logs.clear()


  

    def on_scroll(self, value):
        """When scrolled near bottom, load more"""
        scrollbar = self.list_widget.verticalScrollBar()
        if value >= scrollbar.maximum() - 10:  # near bottom
            # Simulate async loading with delay
            try:
                QTimer.singleShot(200, self.load_more_items)
                self.B_loops = 0
                self.timer_B = QTimer()
                self.timer_B.timeout.connect(self.run_B_limited)
                self.timer_B.start(350)

            except KeyboardInterrupt:
                self.update_log("Loading interrupted")
                pass
            
    def run_B_limited(self):
        self.update_B()
        self.B_loops += 1
        if self.B_loops >= 4:
            self.timer_B.stop()
    



    def on_item_selected(self):
        selected = self.list_widget.currentItem()
        if selected is None:
            self.selected_value = None
            return
        self.update_log(selected)
        self.selected_value = selected.data(Qt.ItemDataRole.UserRole)
        # no toggle logic here

        
    def on_item_clicked(self, item):
        if item is None:
            return
        self.update_log(item.text())
        self.the_item = item.text()
        row = self.list_widget.row(item)

        # toggle logic
        if row == getattr(self, "last_selected_row", -1):
            self.list_widget.clearSelection()
            self.last_selected_row = -1
            self.selected_value = None
            self.update_log("Item deselected (None)")
            return

        # new selection
        self.last_selected_row = row
        self.list_widget.setCurrentRow(row)

        self.selected_value = item.data(Qt.ItemDataRole.UserRole)
        

        # animations remain unchanged
        self.A_loops = 0
        self.timer_A = QTimer()
        self.timer_A.timeout.connect(self.run_A_limited)
        if hasattr(self, "selected_value"):
            self.update_log(f"Item clicked: {self.selected_value}")
        self.timer_A.start(350)





    def run_A_limited(self):
        self.update_A()
        self.A_loops += 1
        if self.A_loops >= 4:
            self.timer_A.stop()

    def run_C_limited(self):
        self.update_C()
        self.C_loops += 1
        if self.C_loops >= 4:
            self.timer_C.stop()

    def run_D_limited(self):
        self.update_D()
        self.D_loops += 1
        if self.D_loops >= 4:
            self.timer_D.stop()

    def update_D(self):
        self.index_D = (self.index_D + 1) % len(self.track_D)
        self.label_D.setText(self.track_D[self.index_D])

    def update_C(self):
        self.index_C = (self.index_C + 1) % len(self.track_C)
        self.label_C.setText(self.track_C[self.index_C])


    def update_B(self):
        self.index_B = (self.index_B + 1) % len(self.track_B)
        self.label_B.setText(self.track_B[self.index_B])

    def update_A(self):
        self.index_A = (self.index_A + 1) % len(self.track_A)
        self.label_A.setText(self.track_A[self.index_A])
        
        
    def resizeEvent(self, event):
        self.adjust_text_box_geometry()
        super().resizeEvent(event)

    def showEvent(self, event):
        self.adjust_text_box_geometry()
        super().showEvent(event)

    def adjust_text_box_geometry(self):
        tbox_x = 200
        tbox_y = 75
        
        current_width = self.size().width()
        current_height = self.size().height()
        x_width = current_width - tbox_x - 50
        y_height = current_height - tbox_y - 50
        if self.text_box.isVisible():
            self.text_box.setGeometry(tbox_x, tbox_y,
                                current_width - tbox_x - 50,
                                current_height - tbox_y - 55)
        self.list_widget.setGeometry(0, tbox_y, tbox_x, current_height - tbox_y - 50)
        self.logs.setGeometry(0, tbox_y, tbox_x, current_height - tbox_y - 50)
        #self.list_dict.setGeometry(0, tbox_y, tbox_x, current_height - tbox_y - 50)

        self.line_edit.setGeometry(200, 25, current_width - tbox_x - 50, 30)

        self.button_1.setGeometry(0, 1, 100, 46)
        self.button_5.setGeometry(100, 1, 100, 46)
        #self.label_header.setGeometry((x_width // 2)+tbox_x-30, 2, 200, 30)
        self.button_2.setGeometry(50+x_width, 75+y_height, 50, 48)
        #self.line_key.setGeometry(200, 74+y_height, current_width - tbox_x - 200, 55)
        LINE_KEY_HEIGHT = 75
        self.line_key.setGeometry(200, 74+y_height, current_width - tbox_x - 200, LINE_KEY_HEIGHT)
        self.button_6.setGeometry((current_width+150)//2, 55, 30, 20)
        position_btn_6 = (current_width+150)//2
        self.smaller_btn.setGeometry(position_btn_6+30, 55, 30, 20)
        self.bigger_btn.setGeometry(position_btn_6 - 30, 55, 30, 20)

        
        

        
        self.line_search.setGeometry(0, 46, 201, 30)
        

        self.button_3.setGeometry(current_width-110, 75+y_height, 60, 48)
        self.button_4.setGeometry(current_width-40, current_height//2 ,30, 30)

        self.function1.setGeometry(current_width - 40, 2*current_height//10, 50, 30)
        self.function2.setGeometry(current_width - 40, 3*current_height//10, 50, 30)
        self.function3.setGeometry(current_width - 40, 4*current_height//10, 50, 30)

        self.list_func1.setGeometry(current_width - 40, 6*current_height//10, 50, 30)
        self.list_func2.setGeometry(current_width - 40, 7*current_height//10, 50, 30)

        self.label_A.setGeometry(5, current_height - 50, 50, 50)
        self.label_B.setGeometry(55, current_height - 50, 50, 50)
        self.label_C.setGeometry(105, current_height - 50, 50, 50)
        self.label_D.setGeometry(145, current_height - 63, 50, 60)

        self.toggle_button.setGeometry(current_width-146, current_height - 55  , 35, 60)  # example position
        self.list_func1.setChecked(True)
        self.list_func1.setChecked(False)
        self.list_func2.setChecked(True)
        self.list_func2.setChecked(False)
        self.list_func1.setChecked(True)

        
        
        
        

        

        

        

        

        

        

        self.list_widget.setStyleSheet(
            """
            QListWidget{
                background-color: black;
                color: #66FF66;
            }

            """
        )
        self.text_box.setStyleSheet(
            """
            QTextEdit{
                background-color:#090136;
                color: #FFA500;
            
            }

            """
        )
        self.line_edit.setStyleSheet(
            """
            QLineEdit{
                background-color: balck;
                color: #fe9380;
            }
            """

        )
        

        self.scroll.setGeometry(
            QRect(
                tbox_x,
                tbox_y,
                x_width,
                y_height
                )
            )
        
        
        
    def current_key(self):
        
        self.key_variable = str(self.line_key.text())
        self.show_k = self.key_variable
        self.update_log(f"Key updated: {str(self.key_variable)}")
    
    def key_position(self):
        cursor_pos = self.line_key.cursorPosition()
        self.str_pos = (cursor_pos//2)
        

    def add_char(self, c):
        
        
        if self.line_key.isEnabled():

            #self.results.append(c)
            self.show_k = self.show_k[:self.str_pos] + c + self.show_k[self.str_pos:]
            self.line_key.setText(self.show_k)   # Update preview
            
            
        else:
            return
        
    def authorized_deletion(self):
        if self.selected_value == None:
            self.C_loops = 0
            self.timer_C = QTimer()
            self.timer_C.timeout.connect(self.run_C_limited)
            self.timer_C.start(350)

            self.D_loops = 0
            self.timer_D = QTimer()
            self.timer_D.timeout.connect(self.run_D_limited)
            self.timer_D.start(350)


        else:

            self.active_trigger = "btn5"
            self.set_editing_enabled_for_btn1(True)

        

    
    

    

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()