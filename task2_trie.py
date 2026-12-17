"""
Задача 2. Розширення функціоналу префіксного дерева.

count_words_with_suffix(pattern) -> int
    Кількість слів, що закінчуються на pattern (з урахуванням регістру).
    Для ефективності паралельно з основним деревом підтримується
    «суфіксне» дерево з перевернутих слів, у кожному вузлі якого
    зберігається кількість слів, що через нього проходять.
    Запит виконується за O(len(pattern)) замість перебору всіх слів.

has_prefix(prefix) -> bool
    Чи існує хоча б одне слово з префіксом prefix (з урахуванням регістру).
    Спуск по дереву за O(len(prefix)) і пошук першого слова в піддереві
    з ранньою зупинкою.
"""

# ===== Базовий клас Trie =====

class TrieNode:
    def __init__(self):
        self.children = {}
        self.value = None


class Trie:
    def __init__(self):
        self.root = TrieNode()
        self.size = 0

    def put(self, key, value=None):
        if not isinstance(key, str) or not key:
            raise TypeError(f"Illegal argument for put: key = {key} must be a non-empty string")

        current = self.root
        for char in key:
            if char not in current.children:
                current.children[char] = TrieNode()
            current = current.children[char]
        if current.value is None:
            self.size += 1
        current.value = value

    def get(self, key):
        if not isinstance(key, str) or not key:
            raise TypeError(f"Illegal argument for get: key = {key} must be a non-empty string")

        current = self.root
        for char in key:
            if char not in current.children:
                return None
            current = current.children[char]
        return current.value

    def delete(self, key):
        if not isinstance(key, str) or not key:
            raise TypeError(f"Illegal argument for delete: key = {key} must be a non-empty string")

        def _delete(node, key, depth):
            if depth == len(key):
                if node.value is not None:
                    node.value = None
                    self.size -= 1
                    return len(node.children) == 0
                return False

            char = key[depth]
            if char in node.children:
                should_delete = _delete(node.children[char], key, depth + 1)
                if should_delete:
                    del node.children[char]
                    return len(node.children) == 0 and node.value is None
            return False

        return _delete(self.root, key, 0)

    def is_empty(self):
        return self.size == 0

    def longest_prefix_of(self, s):
        if not isinstance(s, str) or not s:
            raise TypeError(f"Illegal argument for longestPrefixOf: s = {s} must be a non-empty string")

        current = self.root
        longest_prefix = ""
        current_prefix = ""
        for char in s:
            if char in current.children:
                current = current.children[char]
                current_prefix += char
                if current.value is not None:
                    longest_prefix = current_prefix
            else:
                break
        return longest_prefix

    def keys_with_prefix(self, prefix):
        if not isinstance(prefix, str):
            raise TypeError(f"Illegal argument for keysWithPrefix: prefix = {prefix} must be a string")

        current = self.root
        for char in prefix:
            if char not in current.children:
                return []
            current = current.children[char]

        result = []
        self._collect(current, list(prefix), result)
        return result

    def _collect(self, node, path, result):
        if node.value is not None:
            result.append("".join(path))
        for char, next_node in node.children.items():
            path.append(char)
            self._collect(next_node, path, result)
            path.pop()

    def keys(self):
        result = []
        self._collect(self.root, [], result)
        return result


# ===== Розширення (домашнє завдання) =====




class _CountNode:
    __slots__ = ("children", "count")

    def __init__(self):
        self.children = {}
        self.count = 0


class Homework(Trie):
    def __init__(self):
        super().__init__()
        self._suffix_root = _CountNode()

    # --- синхронізація суфіксного дерева -------------------------------
    def put(self, key, value=None):
        is_new = isinstance(key, str) and key != "" and self.get(key) is None
        super().put(key, value)  # базовий клас сам перевіряє коректність key
        # Слово вважається збереженим, лише якщо value не None (логіка базового Trie)
        if is_new and value is not None:
            self._update_suffix_counts(key, +1)

    def delete(self, key):
        existed = isinstance(key, str) and key != "" and self.get(key) is not None
        result = super().delete(key)
        if existed:
            self._update_suffix_counts(key, -1)
        return result

    def _update_suffix_counts(self, word, delta):
        node = self._suffix_root
        node.count += delta
        for char in reversed(word):
            if char not in node.children:
                node.children[char] = _CountNode()
            child = node.children[char]
            child.count += delta
            if child.count == 0:  # прибираємо порожні гілки
                del node.children[char]
                return
            node = child

    # --- методи домашнього завдання -----------------------------------
    @staticmethod
    def _validate(arg, name):
        if not isinstance(arg, str):
            raise TypeError(f"{name} must be a string, got {type(arg).__name__}")
        if arg == "":
            raise ValueError(f"{name} must be a non-empty string")

    def count_words_with_suffix(self, pattern) -> int:
        self._validate(pattern, "pattern")
        node = self._suffix_root
        for char in reversed(pattern):
            node = node.children.get(char)
            if node is None:
                return 0
        return node.count

    def has_prefix(self, prefix) -> bool:
        self._validate(prefix, "prefix")
        node = self.root
        for char in prefix:
            node = node.children.get(char)
            if node is None:
                return False
        # Перевіряємо, що в піддереві є хоча б одне слово (рання зупинка)
        stack = [node]
        while stack:
            current = stack.pop()
            if current.value is not None:
                return True
            stack.extend(current.children.values())
        return False


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # Перевірка кількості слів, що закінчуються на заданий суфікс
    assert trie.count_words_with_suffix("e") == 1  # apple
    assert trie.count_words_with_suffix("ion") == 1  # application
    assert trie.count_words_with_suffix("a") == 1  # banana
    assert trie.count_words_with_suffix("at") == 1  # cat

    # Перевірка наявності префікса
    assert trie.has_prefix("app") == True  # apple, application
    assert trie.has_prefix("bat") == False
    assert trie.has_prefix("ban") == True  # banana
    assert trie.has_prefix("ca") == True  # cat

    # Додаткові перевірки
    assert trie.count_words_with_suffix("xyz") == 0
    assert trie.count_words_with_suffix("E") == 0  # регістр враховується
    assert trie.has_prefix("App") == False  # регістр враховується
    assert trie.count_words_with_suffix("apple") == 1  # суфікс = все слово

    trie.put("apple", 99)  # повторне додавання не змінює лічильник
    assert trie.count_words_with_suffix("e") == 1

    trie.delete("apple")
    assert trie.count_words_with_suffix("e") == 0
    assert trie.has_prefix("app") == True  # application ще є

    for bad in (None, 123, ["a"], ""):
        for method in (trie.count_words_with_suffix, trie.has_prefix):
            try:
                method(bad)
                raise AssertionError(f"Очікувалась помилка для {bad!r}")
            except (TypeError, ValueError):
                pass

    print("Усі тести пройдено ✅")
