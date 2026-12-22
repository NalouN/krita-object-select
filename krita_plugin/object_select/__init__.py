from krita import DockWidgetFactory, DockWidgetFactoryBase, Krita

from .docker import ObjectSelectDocker
from .extension import ObjectSelectExtension

Krita.instance().addExtension(ObjectSelectExtension(Krita.instance()))
Krita.instance().addDockWidgetFactory(
    DockWidgetFactory("objectSelectDocker", DockWidgetFactoryBase.DockRight, ObjectSelectDocker))
