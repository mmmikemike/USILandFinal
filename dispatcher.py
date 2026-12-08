
class ClassDecl:
    def __init__(self, name, methods):
        self.name = name
        self.methods = methods


class VTable:
    def __init__(self, entries, owning_class_name="?"):
        self.entries = entries
        self.owning_class_name = owning_class_name

    def resolve(self, method_name):
        if method_name not in self.entries:
            raise AttributeError(
                f"{self.owning_class_name} has no method {method_name}"
            )

        return self.entries[method_name]


def build_vtable(class_node, parent_vtable=None):
    entries = {}

    if parent_vtable is not None:
        entries = parent_vtable.entries.copy()

    entries.update(class_node.methods)

    return VTable(entries, class_node.name)


class USIObject:
    def __init__(self, class_descriptor, fields):
        self.class_descriptor = class_descriptor
        self.fields = fields
        self.vtable = class_descriptor


def dispatch(obj, method_name, args, caller_env):
    method = obj.vtable.resolve(method_name)
    return method.call([obj] + args, caller_env)
