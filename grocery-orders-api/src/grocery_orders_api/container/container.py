import inspect
from typing import get_type_hints


class Container:
    def __init__(self, config=None):
        self.config = config or {}
        self.final_class_wired = {}

    def build(self, cls):
        """Build a class and recursively build custom-class constructor dependencies."""
        if cls in self.final_class_wired:
            return self.final_class_wired[cls]

        hints = get_type_hints(cls.__init__)
        constructor_args = {}
        for instance_name, value_name in hints.items():
            if instance_name in ("self", "return"):
                continue
            if inspect.isclass(value_name) and value_name.__module__ != "builtins":
                print(f"Found the class as an instance field: {value_name.__name__}")
                class_object = self.build(value_name)
                constructor_args[instance_name] = class_object
            elif instance_name in self.config:
                constructor_args[instance_name] = self.config[instance_name]

        instance = cls(**constructor_args)
        self.final_class_wired[cls] = instance
        return instance

    def get_object(self, cls):
        return self.build(cls)
