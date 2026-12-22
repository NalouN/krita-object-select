from krita import Krita

from .extension import ObjectSelectExtension

Krita.instance().addExtension(ObjectSelectExtension(Krita.instance()))
