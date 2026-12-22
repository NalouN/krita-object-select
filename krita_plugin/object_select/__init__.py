from krita import DockWidgetFactory, DockWidgetFactoryBase, Krita

from .docker import ObjectSelectDocker
from .extension import ObjectSelectExtension

plugin = ObjectSelectExtension(Krita.instance())
Krita.instance().addExtension(plugin)
Krita.instance().addDockWidgetFactory(
    DockWidgetFactory("objectSelectDocker", DockWidgetFactoryBase.DockRight, lambda: ObjectSelectDocker(plugin.run)))
