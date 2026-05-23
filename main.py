import sys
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
                            
                             )

from PyQt6.QtGui import QIcon
import os
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt, QRect
from header_stack import HeaderStack
from note_stack import NoteStack
from PyQt6.QtCore import Qt, QObject, QEvent
stack = NoteStack("notes.db")
import hashlib


stacker = HeaderStack("headers.db") # *&*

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

        self.setWindowTitle("Encrypted text editor")
        self.setGeometry(x, y, avg_x, avg_y)

        self.text_box = QTextEdit(self)
        self.text_box.cursorPositionChanged.connect(self.update_current_word)
        self.text_box.textChanged.connect(self.box_is_edited)
        self.setMinimumSize(min_x, min_y)

        self.line_edit = QLineEdit(self)
        #self.line_edit.textChanged.connect(self.reset_listWidget)
        self.line_key = QLineEdit(self)
        self.line_key.textChanged.connect(self.current_key)
        self.line_key.cursorPositionChanged.connect(self.key_position)

        self.line_key.setStyleSheet("""
            font-size: 34px;
            padding-top: 3px;
            padding-bottom: 9px;
            background-color: black;
            color: #00FF00;
                       
            
        """)
        



        self.line_search = QLineEdit(self)
        self.line_search.setPlaceholderText('Search headers...')
        self.line_search.textChanged.connect(self.on_search_text_changed)

        self.button_1 = QPushButton("+ Заметка", self)
        self.button_2 = QPushButton("Повт.", self)
        self.button_2.clicked.connect(self.key_enforce)
        self.button_3 = QPushButton("Запри", self)
        self.button_3.clicked.connect(self.handle_full_text)
        #self.button_3.clicked.connect(self.deactivate_editor)

        self.button_4 = QPushButton("✎", self)
        self.label_header = QLabel("Идентификатор", self)

        self.button_5 = QPushButton("-Удалить", self)
        self.button_5.clicked.connect(self.authorized_deletion)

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
        self.toggle_button.raise_()
        
        self.toggle_button.clicked.connect(self.toggle_text_box)
        




        self.function1 = QRadioButton("А", self)
        self.function2 = QRadioButton("Б", self)
        self.function3 = QRadioButton("В", self)

        self.list_func1 = QRadioButton("И", self)
        
        self.list_func2 = QRadioButton("С", self)

        self.button_group1 = QButtonGroup(self)     
        self.button_group2 = QButtonGroup(self)

        self.wheel_filter = WheelForwarder()


        self.line_edit.setPlaceholderText("Заголовок...")
        self.line_key.setPlaceholderText("Ключ...")

        


        self.active_trigger = None  # will be "btn1" or "btn4"

        self.initUI()

        
        
        





        

    def initUI(self):
        self.text_box.setPlaceholderText("Пиши здесь...")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # do NOT add any layout
        # text_box and list_widget are controlled by geometry only

        self.list_widget = QListWidget()
        self.list_dict = QListWidget()
        self.list_widget.setParent(central_widget)
        self.list_dict.setParent(central_widget)
        self.text_box.setParent(central_widget)
        self.line_edit.setParent(central_widget)
        self.line_key.setParent(central_widget)
        self.line_search.setParent(central_widget)
        self.button_1.setParent(central_widget)
        self.button_2.setParent(central_widget)
        self.button_3.setParent(central_widget)
        self.button_4.setParent(central_widget)
        self.button_5.setParent(central_widget)
        self.function1.setParent(central_widget)
        self.function2.setParent(central_widget)
        self.function3.setParent(central_widget)
        self.list_func1.setParent(central_widget)
        self.list_func2.setParent(central_widget)
        self.label_A.setParent(central_widget)
        self.label_B.setParent(central_widget)
        self.label_header.setParent(central_widget)
        self.toggle_button.setParent(central_widget)

        self.toggle_button.raise_()  # make it clickable

        # connect list events
        self.list_widget.itemSelectionChanged.connect(self.on_item_selected)
        self.list_widget.itemClicked.connect(self.on_item_clicked)

        self.list_widget.verticalScrollBar().valueChanged.connect(self.on_scroll)
        self.list_dict.verticalScrollBar().valueChanged.connect(self.on_scroll)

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

        self.function1.toggled.connect(self.radio_button_changedv1)
        self.function2.toggled.connect(self.radio_button_changedv1)
        self.function3.toggled.connect(self.radio_button_changedv1)

        self.list_func1.toggled.connect(self.radio_button_changedv2)
        self.list_func2.toggled.connect(self.radio_button_changedv2)

        self.button_1.clicked.connect(self.activate_editor_from_btn1)
        self.button_4.clicked.connect(self.activate_editor_from_btn4)
        


        # --- INITIAL DISABLE STATE ---
        self.set_editing_enabled(False)

    def on_search_text_changed(self):
        search_term = self.line_search.text()
        results = stacker.search_by_header(search_term)  # Get search results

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
        print(word)

    
        

    def handle_full_text(self):
        print("done7")
        
        full_text = self.text_box.toPlainText()
        head = self.line_edit.text()
        note = self.selected_value
        key = str(sha256_hash(self.key_variable))




        print("a",full_text.strip())
        print("b", head.strip())
        print("c",key.strip())


        
        if full_text.strip() and head.strip() and key.strip()!=sha256_hash(""):
            print("Times: ", self.times)

            if self.active_trigger == "btn4" and self.times > 3:
                print("done")
                stacker.add_header(head, str(note))
                stack.add_note_secure(str(note), full_text, key)
                self.reset_listWidget()


            elif self.active_trigger == "btn4" and self.times == 3:
                print("your done btn4 3 times")
                pass

        
            elif self.active_trigger == "btn1":
                note_id = str(sha256_hash(head))
                print("done8")
                stacker.add_header(head, note_id)
                

                stack.add_note_secure(note_id, full_text, key)
                

            
            
            self.set_editing_enabled_for_btn1(False)

            print("----- FULL TEXT SUBMISSION -----")
            print(full_text)
            print("--------------------------------")
            self.text_box.clear()   # flush after submission

            self.line_edit.clear()
            self.text_box.clear()
            self.line_key.clear()
            print("\nFINAL OUTPUT (results list):")
            #print(self.results)
            #print("As string:", "".join(self.results))
            #self.results = []
            self.deactivate_editor()
            self.times = 0

            
            


        else:
            if self.active_trigger == "btn5":
                self.set_editing_enabled_for_btn1(False)
                self.active_trigger = ""

            elif self.active_trigger == "btn1" and not full_text and not head and key == sha256_hash(""):
                self.set_editing_enabled_for_btn1(False)
                self.active_trigger = ""

            elif self.active_trigger == "btn4" and full_text and head and key == sha256_hash(""):
                
                stacker.add_header(head, note)
                self.line_edit.clear()
                self.text_box.clear()
                self.set_editing_enabled_for_btn1(False)
                self.active_trigger == ""
                self.times = 0

            #extra_text = "Empty"
            #self.text_box.setPlainText(extra_text)
            self.D_loops = 0
            self.timer_D = QTimer()
            self.timer_D.timeout.connect(self.run_D_limited)
            self.timer_D.start(350)
            return

        
        



    def set_editing_enabled(self, enabled):
        self.line_edit.setEnabled(enabled)
        #self.text_box.setEnabled(enabled)
        self.text_box.setReadOnly(not enabled)
        self.text_box.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.text_box.viewport().installEventFilter(self.wheel_filter)
        self.line_key.setEnabled(enabled)
        self.function1.setEnabled(enabled)
        self.function2.setEnabled(enabled)
        self.function3.setEnabled(enabled)
        self.button_2.setEnabled(enabled)
        self.button_3.setEnabled(enabled)

    def set_editing_enabled_for_btn1(self, enabled):
        if self.active_trigger == "btn5":
            self.line_key.setEnabled(enabled)
            self.button_2.setEnabled(enabled)
            self.button_3.setEnabled(enabled)

            
            self.button_4.setEnabled(not enabled)
            self.list_widget.setEnabled(not enabled)
            self.line_search.setEnabled(not enabled)
            self.button_5.setEnabled(not enabled)
            return "done"
        
        self.line_edit.setEnabled(enabled)

        self.line_key.setEnabled(enabled)
        self.function1.setEnabled(enabled)
        self.function2.setEnabled(enabled)
        self.function3.setEnabled(enabled)
        self.button_3.setEnabled(enabled)
        

        if self.active_trigger == "btn1":
            self.text_box.setReadOnly(not enabled)
            self.button_5.setEnabled(not enabled)
            self.button_2.setEnabled(not enabled and enabled)

        elif self.active_trigger == "btn4":
            #self.text_box.setEnabled(not enabled)
            self.button_5.setEnabled(not enabled)
            if self.selected_value == self.error:
                print("error happened so exiting")
                self.line_edit.clear()
                self.line_key.clear()
                self.error = ""
                self.text_box.setReadOnly(not enabled)
            else:
                self.text_box.setReadOnly(enabled)

            self.button_2.setEnabled(enabled)
        self.text_box.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.text_box.viewport().installEventFilter(self.wheel_filter)

        self.list_widget.setEnabled(not enabled)
        self.line_search.setEnabled(not enabled)
        self.button_4.setEnabled(not enabled)
        self.button_1.setEnabled(not enabled)
        
    def box_is_edited(self):
        self.times += 1
        print("shit changed", self.times)
        

    def activate_editor_from_btn1(self):
        self.active_trigger = "btn1"
        self.set_editing_enabled_for_btn1(True)

    def activate_editor_from_btn4(self):
        if self.selected_value == None:
            print(self.selected_value)
            self.C_loops = 0
            self.timer_C = QTimer()
            self.timer_C.timeout.connect(self.run_C_limited)
            self.timer_C.start(350)
            
        else:
            #self.line_edit.setEnabled(True)
            print("is it coooool: ", self.line_edit.isEnabled())
            print("the item is: ", self.the_item)
            self.line_edit.setText(self.the_item)
            self.list_widget.setEnabled(False)
            
            self.line_search.setEnabled(False)
            self.active_trigger = "btn4"
            self.set_editing_enabled_for_btn1(True)
            retrieved = stack.get_note(self.selected_value)
            self.text_box.setPlainText(retrieved)

    def deactivate_editor(self):
        if self.active_trigger == "btn4":
            self.list_widget.setEnabled(True)
            self.line_search.setEnabled(True)
        print("Last activator:", self.active_trigger)
        self.set_editing_enabled(False)
        self.active_trigger = None


    def key_enforce(self):
        print("::::::::::::::",self.times)
        print(self.active_trigger)
        if self.key_variable:

            if self.active_trigger == "btn5":
                
                
                id = stack.delete_note(self.selected_value,sha256_hash(self.key_variable)) 
                print("id::", id, " val::", self.selected_value)   
                if id == self.selected_value:
                    self.set_editing_enabled_for_btn1(False)
                    stacker.delete_header(self.selected_value)

                    self.line_key.clear()
                    self.active_trigger = ""
                    self.list_widget.clear()
                    self.reset_listWidget(self)
                return

            self.button_3.setEnabled(True)
            #self.text_box.setEnabled(True)
            self.text_box.setReadOnly(False)
            self.text_box.viewport().removeEventFilter(self.wheel_filter)

            if self.active_trigger == "btn4" and self.times == 1:
                
                self.text_box.clear()
                retrieved = stack.get_note_decrypt(self.selected_value, sha256_hash(self.key_variable))
                try:
                    if self.selected_value in retrieved:
                        self.error = retrieved
                        self.set_editing_enabled_for_btn1(False)
                    
                        print("decryption failed s00000 bad")
                        self.times = 0
                        return
                    else:
                        self.text_box.setPlainText(retrieved)
                except:
                    if retrieved == None:
                        self.text_box.setPlainText("No file found.")



            elif self.active_trigger == "btn1":
                pass
            
        else:
            print("save first")
            


    def radio_button_changedv1(self):
        radio_button = self.sender()
        self.model = radio_button
        if radio_button.isChecked():
            print(f"{radio_button.text()} selected")

    def radio_button_changedv2(self):
        radio_button = self.sender()
        print(f"{radio_button} selected!!!!!!")
        if radio_button.text() == "И" and not self.list_widget.isVisible():
            self.list_widget.show()
            self.list_dict.hide()
        elif radio_button.text() == "С" and self.list_widget.isVisible():
            self.list_widget.hide()
            self.list_dict.show()




        #self.setLayout(layout)
    def toggle_text_box(self):
        print("hi")
        if self.scroll.isVisible():
            #self.text_box.hide()
            self.scroll.hide()
        else:
            #self.text_box.show()
            self.scroll.show()
    

    def load_more_items(self):
        batch = stacker.get_next(self.batch_size)
        #print(f"New color: {self.color_B}")
        #self.label_B.setStyleSheet(f"font-size: 40px; color: {self.color_B};")
        print(batch)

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
        stacker.reset()
        self.load_more_items()
            
            
            


  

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
                print("\nitems ran out")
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
        print(selected)
        self.selected_value = selected.data(Qt.ItemDataRole.UserRole)
        # no toggle logic here

        
    def on_item_clicked(self, item):
        if item is None:
            return
        print(item.text())
        self.the_item = item.text()
        row = self.list_widget.row(item)

        # toggle logic
        if row == getattr(self, "last_selected_row", -1):
            self.list_widget.clearSelection()
            self.last_selected_row = -1
            self.selected_value = None
            print("Unselected item. VALUE = None")
            return

        # new selection
        self.last_selected_row = row
        self.list_widget.setCurrentRow(row)

        self.selected_value = item.data(Qt.ItemDataRole.UserRole)
        print("Selected:", self.selected_value)

        # animations remain unchanged
        self.A_loops = 0
        self.timer_A = QTimer()
        self.timer_A.timeout.connect(self.run_A_limited)
        if hasattr(self, "selected_value"):
            print("VALUE:", self.selected_value)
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
        self.list_dict.setGeometry(0, tbox_y, tbox_x, current_height - tbox_y - 50)

        self.line_edit.setGeometry(200, 25, current_width - tbox_x - 50, 30)

        self.button_1.setGeometry(0, 1, 100, 50)
        self.button_5.setGeometry(100, 1, 100, 50)
        self.label_header.setGeometry((x_width // 2)+tbox_x-30, 2, 200, 30)
        self.button_2.setGeometry(50+x_width, 71+y_height, 50, 58)
        #self.line_key.setGeometry(200, 74+y_height, current_width - tbox_x - 200, 55)
        LINE_KEY_HEIGHT = 75
        self.line_key.setGeometry(200, 74+y_height, current_width - tbox_x - 200, LINE_KEY_HEIGHT)
        

        
        self.line_search.setGeometry(0, 46, 201, 30)
        

        self.button_3.setGeometry(current_width-110, 71+y_height, 60, 58)
        self.button_4.setGeometry(current_width-145, 93+y_height,30, 36)

        self.function1.setGeometry(current_width - 40, 2*current_height//10, 50, 30)
        self.function2.setGeometry(current_width - 40, 3*current_height//10, 50, 30)
        self.function3.setGeometry(current_width - 40, 4*current_height//10, 50, 30)

        self.list_func1.setGeometry(current_width - 40, 6*current_height//10, 50, 30)
        self.list_func2.setGeometry(current_width - 40, 7*current_height//10, 50, 30)

        self.label_A.setGeometry(5, current_height - 50, 50, 50)
        self.label_B.setGeometry(55, current_height - 50, 50, 50)
        self.label_C.setGeometry(105, current_height - 50, 50, 50)
        self.label_D.setGeometry(145, current_height - 63, 50, 60)

        self.toggle_button.setGeometry(current_width-145, current_height - 52, 30, 25)  # example position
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
        
        self.button_1.setStyleSheet(
            """
                QPushButton{
                    background-color: black;
                    color: green;
                }
                QPushButton:hover{
                    
                    color: lightgreen;
                
                }

                """

        )
        

        self.button_5.setStyleSheet(
            """
                QPushButton{
                    background-color: black;
                    color: green;
                }
                QPushButton:hover{
                    
                    color: red;
                
                }

                """

        )

        self.button_4.setStyleSheet(
            """
                QPushButton{
                    background-color: black;
                    color: green;
                }
                QPushButton:hover{
                    
                    color: #00FFFF;
                
                }

                """

        )

        self.button_3.setStyleSheet(
            """
                QPushButton{
                    background-color: black;
                    color: green;
                }
                QPushButton:hover{
                    
                    color: #00FFFF;
                
                }

                """

        )

        self.button_2.setStyleSheet(
            """
                QPushButton{
                    background-color: black;
                    color: green;
                }
                QPushButton:hover{
                    
                    color: #00FFFF;
                
                }

                """

        )

        

        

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
        
        self.list_func1.setChecked(True)
        self.list_func1.setChecked(False)
        self.list_func2.setChecked(True)
        self.list_func2.setChecked(False)
        self.list_func1.setChecked(True)
        
    def current_key(self):
        
        self.key_variable = str(self.line_key.text())
        self.show_k = self.key_variable
        print("now ", self.key_variable)
    
    def key_position(self):
        cursor_pos = self.line_key.cursorPosition()
        self.str_pos = (cursor_pos//2)
        print("Cursor position:", self.str_pos)

    def add_char(self, c):
        
        
        if self.line_key.isEnabled():

            #self.results.append(c)
            self.show_k = self.show_k[:self.str_pos] + c + self.show_k[self.str_pos:]
            self.line_key.setText(self.show_k)   # Update preview
            print("Pressed:", c)
            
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