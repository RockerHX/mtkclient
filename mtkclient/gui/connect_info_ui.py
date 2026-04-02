# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'connect_info.ui'
##
## Created by: Qt User Interface Compiler version 6.11.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel,
    QPushButton, QSizePolicy, QVBoxLayout, QWidget)

class Ui_ConnectInfoForm(object):
    def setupUi(self, ConnectInfoForm):
        if not ConnectInfoForm.objectName():
            ConnectInfoForm.setObjectName(u"ConnectInfoForm")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(ConnectInfoForm.sizePolicy().hasHeightForWidth())
        ConnectInfoForm.setSizePolicy(sizePolicy)
        self.verticalLayout_ci = QVBoxLayout(ConnectInfoForm)
        self.verticalLayout_ci.setSpacing(0)
        self.verticalLayout_ci.setObjectName(u"verticalLayout_ci")
        self.verticalLayout_ci.setContentsMargins(0, 0, 0, 0)
        self.quickStartCard = QFrame(ConnectInfoForm)
        self.quickStartCard.setObjectName(u"quickStartCard")
        self.quickStartCard.setFrameShape(QFrame.Shape.StyledPanel)
        self.quickStartCard.setFrameShadow(QFrame.Shadow.Raised)
        self.quickStartLayout = QVBoxLayout(self.quickStartCard)
        self.quickStartLayout.setSpacing(12)
        self.quickStartLayout.setObjectName(u"quickStartLayout")
        self.quickStartLayout.setContentsMargins(16, 16, 16, 16)
        self.quickStartTitle = QLabel(self.quickStartCard)
        self.quickStartTitle.setObjectName(u"quickStartTitle")

        self.quickStartLayout.addWidget(self.quickStartTitle)

        self.quickStartSubtitle = QLabel(self.quickStartCard)
        self.quickStartSubtitle.setObjectName(u"quickStartSubtitle")
        self.quickStartSubtitle.setWordWrap(True)

        self.quickStartLayout.addWidget(self.quickStartSubtitle)

        self.stepsLayout = QHBoxLayout()
        self.stepsLayout.setSpacing(12)
        self.stepsLayout.setObjectName(u"stepsLayout")
        self.stepCard1 = QFrame(self.quickStartCard)
        self.stepCard1.setObjectName(u"stepCard1")
        self.stepCard1.setMinimumSize(QSize(0, 140))
        self.stepCard1.setFrameShape(QFrame.Shape.StyledPanel)
        self.stepCard1.setFrameShadow(QFrame.Shadow.Raised)
        self.stepCard1Layout = QVBoxLayout(self.stepCard1)
        self.stepCard1Layout.setSpacing(8)
        self.stepCard1Layout.setObjectName(u"stepCard1Layout")
        self.stepCard1Layout.setContentsMargins(14, 14, 14, 14)
        self.stepNumber1 = QLabel(self.stepCard1)
        self.stepNumber1.setObjectName(u"stepNumber1")
        self.stepNumber1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.stepCard1Layout.addWidget(self.stepNumber1)

        self.stepTitle1 = QLabel(self.stepCard1)
        self.stepTitle1.setObjectName(u"stepTitle1")
        self.stepTitle1.setMinimumSize(QSize(0, 24))

        self.stepCard1Layout.addWidget(self.stepTitle1)

        self.stepBody1 = QLabel(self.stepCard1)
        self.stepBody1.setObjectName(u"stepBody1")
        self.stepBody1.setMinimumSize(QSize(0, 46))
        self.stepBody1.setWordWrap(True)

        self.stepCard1Layout.addWidget(self.stepBody1)


        self.stepsLayout.addWidget(self.stepCard1)

        self.stepCard2 = QFrame(self.quickStartCard)
        self.stepCard2.setObjectName(u"stepCard2")
        self.stepCard2.setMinimumSize(QSize(0, 140))
        self.stepCard2.setFrameShape(QFrame.Shape.StyledPanel)
        self.stepCard2.setFrameShadow(QFrame.Shadow.Raised)
        self.stepCard2Layout = QVBoxLayout(self.stepCard2)
        self.stepCard2Layout.setSpacing(8)
        self.stepCard2Layout.setObjectName(u"stepCard2Layout")
        self.stepCard2Layout.setContentsMargins(14, 14, 14, 14)
        self.stepNumber2 = QLabel(self.stepCard2)
        self.stepNumber2.setObjectName(u"stepNumber2")
        self.stepNumber2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.stepCard2Layout.addWidget(self.stepNumber2)

        self.stepTitle2 = QLabel(self.stepCard2)
        self.stepTitle2.setObjectName(u"stepTitle2")
        self.stepTitle2.setMinimumSize(QSize(0, 24))

        self.stepCard2Layout.addWidget(self.stepTitle2)

        self.stepBody2 = QLabel(self.stepCard2)
        self.stepBody2.setObjectName(u"stepBody2")
        self.stepBody2.setMinimumSize(QSize(0, 46))
        self.stepBody2.setWordWrap(True)

        self.stepCard2Layout.addWidget(self.stepBody2)


        self.stepsLayout.addWidget(self.stepCard2)

        self.stepCard3 = QFrame(self.quickStartCard)
        self.stepCard3.setObjectName(u"stepCard3")
        self.stepCard3.setMinimumSize(QSize(0, 140))
        self.stepCard3.setFrameShape(QFrame.Shape.StyledPanel)
        self.stepCard3.setFrameShadow(QFrame.Shadow.Raised)
        self.stepCard3Layout = QVBoxLayout(self.stepCard3)
        self.stepCard3Layout.setSpacing(8)
        self.stepCard3Layout.setObjectName(u"stepCard3Layout")
        self.stepCard3Layout.setContentsMargins(14, 14, 14, 14)
        self.stepNumber3 = QLabel(self.stepCard3)
        self.stepNumber3.setObjectName(u"stepNumber3")
        self.stepNumber3.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.stepCard3Layout.addWidget(self.stepNumber3)

        self.stepTitle3 = QLabel(self.stepCard3)
        self.stepTitle3.setObjectName(u"stepTitle3")
        self.stepTitle3.setMinimumSize(QSize(0, 24))

        self.stepCard3Layout.addWidget(self.stepTitle3)

        self.stepBody3 = QLabel(self.stepCard3)
        self.stepBody3.setObjectName(u"stepBody3")
        self.stepBody3.setMinimumSize(QSize(0, 46))
        self.stepBody3.setWordWrap(True)

        self.stepCard3Layout.addWidget(self.stepBody3)


        self.stepsLayout.addWidget(self.stepCard3)

        self.stepsLayout.setStretch(0, 1)
        self.stepsLayout.setStretch(1, 1)
        self.stepsLayout.setStretch(2, 1)

        self.quickStartLayout.addLayout(self.stepsLayout)

        self.footerLayout = QHBoxLayout()
        self.footerLayout.setSpacing(10)
        self.footerLayout.setObjectName(u"footerLayout")
        self.quickStartTipLabel = QLabel(self.quickStartCard)
        self.quickStartTipLabel.setObjectName(u"quickStartTipLabel")
        self.quickStartTipLabel.setWordWrap(True)

        self.footerLayout.addWidget(self.quickStartTipLabel)

        self.showdebugbtn = QPushButton(self.quickStartCard)
        self.showdebugbtn.setObjectName(u"showdebugbtn")
        self.showdebugbtn.setMinimumSize(QSize(0, 38))

        self.footerLayout.addWidget(self.showdebugbtn)


        self.quickStartLayout.addLayout(self.footerLayout)


        self.verticalLayout_ci.addWidget(self.quickStartCard)


        self.retranslateUi(ConnectInfoForm)

        QMetaObject.connectSlotsByName(ConnectInfoForm)
    # setupUi

    def retranslateUi(self, ConnectInfoForm):
        self.quickStartTitle.setText(QCoreApplication.translate("ConnectInfoForm", u"Quick Start", None))
        self.quickStartSubtitle.setText(QCoreApplication.translate("ConnectInfoForm", u"Follow these steps while MTKClient waits for the handshake and device initialization.", None))
        self.stepNumber1.setText(QCoreApplication.translate("ConnectInfoForm", u"1", None))
        self.stepTitle1.setText(QCoreApplication.translate("ConnectInfoForm", u"Power Off", None))
        self.stepBody1.setText(QCoreApplication.translate("ConnectInfoForm", u"Shut the phone down completely before connecting it. A full power-off gives the best chance of entering BootROM or Preloader mode.", None))
        self.stepNumber2.setText(QCoreApplication.translate("ConnectInfoForm", u"2", None))
        self.stepTitle2.setText(QCoreApplication.translate("ConnectInfoForm", u"Connect USB", None))
        self.stepBody2.setText(QCoreApplication.translate("ConnectInfoForm", u"Attach the USB cable. Hold one or both volume buttons if your device needs them for BootROM; skip buttons for standard Preloader entry.", None))
        self.stepNumber3.setText(QCoreApplication.translate("ConnectInfoForm", u"3", None))
        self.stepTitle3.setText(QCoreApplication.translate("ConnectInfoForm", u"Use Test Point If Needed", None))
        self.stepBody3.setText(QCoreApplication.translate("ConnectInfoForm", u"If the device still does not respond, short the test point to ground and try again. Open the debug log for more detail.", None))
        self.quickStartTipLabel.setText(QCoreApplication.translate("ConnectInfoForm", u"Tip: BootROM usually needs volume-key combos. Preloader mode usually works by connecting the cable without pressing buttons.", None))
        self.showdebugbtn.setText(QCoreApplication.translate("ConnectInfoForm", u"Show Debug Log", None))
        pass
    # retranslateUi

