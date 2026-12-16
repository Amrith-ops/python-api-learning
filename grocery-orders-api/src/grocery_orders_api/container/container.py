import inspect
from typing import get_type_hints


class Container:
    def __init__(self, config=None):
        self.config = config or {}
        self.final_class_wired = {}

    def register(self, cls, instance):
        self.final_class_wired[cls] = instance

    def build(self, cls):
        """
        Build this class recursively.

        For constructor arguments that are themselves classes, build the
        dependency class first, then pass that instance into this constructor.
        While constructing a recursive function ask these question in step by step:
        1. What is the logic which you want to repeatedly execute across shrinking output?
        2. When you want or under which condition you want to self-call the function? (for ex
        in this case when a field is a class type do a self call)
        3. What is the output which you want to return repeatedly once recursive function call
        completes the execution? (for ex here returing a instance by passing dependency classes
        in constructor arguments)
        4. When should the recursive function execution stops i.e what is the smallest function?
        (for ex here a recursive function stops when there are no more class dependencies i,e a
        class should only have instance fields like str, int etc no custom classes
        )
        How does a final output builds like:
            build(build(build(reposervice)))
        """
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
