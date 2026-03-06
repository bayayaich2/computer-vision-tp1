from PyQt5 import QtWidgets, uic, QtGui
from PyQt5.QtWidgets import QFileDialog
from PyQt5.QtGui import QPixmap
import cv2
import sys
import matplotlib.pyplot as plt

qtcreator_file = "designer.ui"
Ui_MainWindow, QtBaseClass = uic.loadUiType(qtcreator_file)

class DesignWindow(QtWidgets.QMainWindow, Ui_MainWindow):

    def __init__(self):
        super(DesignWindow, self).__init__()
        self.setupUi(self)

        self.img = None
        self.gray_img = None

        self.btn_parcourir.clicked.connect(self.get_image)
        self.btn_rouge.clicked.connect(self.showRedChannel)
        self.btn_vert.clicked.connect(self.showGreenChannel)
        self.btn_bleu.clicked.connect(self.showBlueChannel)
        self.btn_hist_original.clicked.connect(self.show_HistColor)
        self.btn_valider.clicked.connect(self.show_UpdatedImgGray)
        self.btn_hist_gray.clicked.connect(self.show_HistGray)

  
    def convert_cv_qt(self, cv_image):
        h, w, ch = cv_image.shape
        bytes_per_line = ch * w
        cv_image_Qt_format = QtGui.QImage(cv_image.data, w, h,
                                          bytes_per_line, QtGui.QImage.Format_BGR888)
        return QPixmap.fromImage(cv_image_Qt_format)

    
    def showDimensions(self, img):
        h, w = img.shape[:2]
        ch = 1 if len(img.shape) == 2 else img.shape[2]
        self.label_dimensions.setText(f"Hauteur: {h} px, Largeur: {w} px, Canaux: {ch}")

  
    def get_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Ouvrir Image", "",
                                                   "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.img = cv2.imread(file_path)
            self.showDimensions(self.img)
            pixmap = self.convert_cv_qt(self.img)
            self.label_image.setPixmap(pixmap)

    def showRedChannel(self):
        r = self.img[:, :, 2]
        img_r = cv2.merge([r*0, r*0, r])
        pixmap = self.convert_cv_qt(img_r)
        self.label_red.setPixmap(pixmap)

    def showGreenChannel(self):
        g = self.img[:, :, 1]
        img_g = cv2.merge([g*0, g, g*0])
        pixmap = self.convert_cv_qt(img_g)
        self.label_green.setPixmap(pixmap)

    def showBlueChannel(self):
        b = self.img[:, :, 0]
        img_b = cv2.merge([b, b*0, b*0])
        pixmap = self.convert_cv_qt(img_b)
        self.label_blue.setPixmap(pixmap)

    def show_HistColor(self):
        colors = ('b', 'g', 'r')
        plt.figure()
        for i, col in enumerate(colors):
            hist = cv2.calcHist([self.img], [i], None, [256], [0, 256])
            plt.plot(hist, color=col)
        plt.title("Histogramme Couleur")
        plt.savefig("Color_Histogram.png")
        plt.close()
        img_hist = cv2.imread("Color_Histogram.png")
        pixmap = self.convert_cv_qt(img_hist)
        self.label_hist_original.setPixmap(pixmap)

    def getContrast(self):
        return float(self.input_contrast.text())

    def getBrightness(self):
        return float(self.input_brightness.text())

    def show_UpdatedImgGray(self):
        gray = cv2.cvtColor(self.img, cv2.COLOR_BGR2GRAY)
        alpha = self.getContrast()
        beta = self.getBrightness()
        updated = cv2.convertScaleAbs(gray, alpha=alpha, beta=beta)
        self.gray_img = updated 
        self.label_result.setPixmap(self.convert_cv_qt(cv2.cvtColor(updated, cv2.COLOR_GRAY2BGR)))

    def show_HistGray(self):
        hist = cv2.calcHist([self.gray_img], [0], None, [256], [0, 256])
        plt.figure()
        plt.plot(hist, color='k')
        plt.title("Histogramme Gris")
        plt.savefig("Gray_Histogram.png")
        plt.close()
        img_hist = cv2.imread("Gray_Histogram.png")
        pixmap = self.convert_cv_qt(img_hist)
        self.label_hist_gray.setPixmap(pixmap)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = DesignWindow()
    window.show()
    sys.exit(app.exec_())