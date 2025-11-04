from PySide6.QtWidgets import QStyledItemDelegate, QApplication, QStyleOptionButton, QStyle
from PySide6.QtCore import QRect, Qt, QEvent

class CenterCheckDelegate(QStyledItemDelegate):
    def _checkbox_rect(self, option):
        style = QApplication.style()
        w = style.pixelMetric(QStyle.PM_IndicatorWidth)
        h = style.pixelMetric(QStyle.PM_IndicatorHeight)
        x = option.rect.x() + (option.rect.width() - w) // 2
        y = option.rect.y() + (option.rect.height() - h) // 2
        return QRect(x, y, w, h)

    def paint(self, painter, option, index):
        value = index.data(Qt.CheckStateRole)
        if value is None:
            super().paint(painter, option, index)
            return

        opt = QStyleOptionButton()
        opt.state |= QStyle.State_Enabled
        if value == Qt.Checked:
            opt.state |= QStyle.State_On
        else:
            opt.state |= QStyle.State_Off

        opt.rect = self._checkbox_rect(option)
        style = QApplication.style()
        style.drawControl(QStyle.CE_CheckBox, opt, painter)

    def editorEvent(self, event, model, option, index):
        if not (index.flags() & Qt.ItemIsUserCheckable) or not (index.flags() & Qt.ItemIsEnabled):
            return False

        if event.type() == QEvent.MouseButtonRelease:
            value = index.data(Qt.CheckStateRole) or Qt.Unchecked
            new_value = Qt.Unchecked if value == Qt.Checked else Qt.Checked
            model.setData(index, new_value, Qt.CheckStateRole)
            return True

        return False
