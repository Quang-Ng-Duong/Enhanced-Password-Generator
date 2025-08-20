# cSpell:ignore padx pady columnspan rowspan textvariable yscrollcommand yview
import random
import string
import tkinter as tk
from tkinter import ttk, messagebox
import secrets
import json
import os
from datetime import datetime
import re

class PasswordGenerator:
    def __init__(self):
        # Define character sets
        self.lowercase = string.ascii_lowercase
        self.uppercase = string.ascii_uppercase
        self.digits = string.digits
        self.symbols = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        self.similar_chars = "il1Lo0O"  # Characters that look similar
        self.ambiguous_chars = "{}[]()/\\'\"`~,;.<>"  # Potentially problematic chars

        # Load settings
        self.settings_file = "password_settings.json"
        self.history_file = "password_history.json"
        self.load_settings()

    def load_settings(self):
        """Load user settings from file"""
        default_settings = {
            "default_length": 12,
            "default_uppercase": True,
            "default_lowercase": True,
            "default_digits": True,
            "default_symbols": True,
            "exclude_similar": False,
            "exclude_ambiguous": False,
            "custom_symbols": "",
            "save_history": False
        }

        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    self.settings = {**default_settings, **json.load(f)}
            else:
                self.settings = default_settings
        except:
            self.settings = default_settings

    def save_settings(self):
        """Save current settings to file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except:
            pass  # Fail silently if can't save

    def save_to_history(self, password, settings_used):
        """Save generated password to history"""
        if not self.settings.get("save_history", False):
            return

        try:
            history = []
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r') as f:
                    history = json.load(f)

            # Add new entry
            entry = {
                "timestamp": datetime.now().isoformat(),
                "password": password,
                "length": len(password),
                "settings": settings_used
            }
            history.append(entry)

            # Keep only last 100 entries
            history = history[-100:]

            with open(self.history_file, 'w') as f:
                json.dump(history, f, indent=2)
        except:
            pass  # Fail silently if can't save
        
    def generate_password(self, length=12, include_uppercase=True, include_lowercase=True,
                         include_digits=True, include_symbols=True, unique_chars=False,
                         exclude_similar=False, exclude_ambiguous=False, custom_symbols="",
                         ensure_complexity=True):
        """
        Generate a random password with specified criteria

        Args:
            length (int): Length of the password
            include_uppercase (bool): Include uppercase letters
            include_lowercase (bool): Include lowercase letters
            include_digits (bool): Include digits
            include_symbols (bool): Include symbols
            unique_chars (bool): Ensure all characters are unique
            exclude_similar (bool): Exclude similar-looking characters
            exclude_ambiguous (bool): Exclude ambiguous characters
            custom_symbols (str): Custom symbol set to use instead of default
            ensure_complexity (bool): Ensure at least one char from each selected type

        Returns:
            str: Generated password
        """
        if length <= 0:
            raise ValueError("Password length must be positive")

        # Build character pool based on requirements
        char_pool = ""
        required_chars = []  # For ensuring complexity

        if include_lowercase:
            chars = self.lowercase
            if exclude_similar:
                chars = ''.join(c for c in chars if c not in self.similar_chars)
            char_pool += chars
            if ensure_complexity and chars:
                required_chars.append(secrets.choice(chars))

        if include_uppercase:
            chars = self.uppercase
            if exclude_similar:
                chars = ''.join(c for c in chars if c not in self.similar_chars)
            char_pool += chars
            if ensure_complexity and chars:
                required_chars.append(secrets.choice(chars))

        if include_digits:
            chars = self.digits
            if exclude_similar:
                chars = ''.join(c for c in chars if c not in self.similar_chars)
            char_pool += chars
            if ensure_complexity and chars:
                required_chars.append(secrets.choice(chars))

        if include_symbols:
            chars = custom_symbols if custom_symbols else self.symbols
            if exclude_ambiguous:
                chars = ''.join(c for c in chars if c not in self.ambiguous_chars)
            char_pool += chars
            if ensure_complexity and chars:
                required_chars.append(secrets.choice(chars))

        if not char_pool:
            raise ValueError("At least one character type must be selected")

        if unique_chars and length > len(char_pool):
            raise ValueError(f"Cannot generate {length} unique characters from pool of {len(char_pool)}")

        # Generate password
        if unique_chars:
            if ensure_complexity and required_chars:
                # Ensure required chars are included
                remaining_length = length - len(required_chars)
                if remaining_length < 0:
                    raise ValueError("Cannot ensure complexity with current settings")
                available_chars = ''.join(c for c in char_pool if c not in required_chars)
                additional_chars = random.sample(available_chars, remaining_length)
                password_chars = required_chars + additional_chars
                random.shuffle(password_chars)
                password = ''.join(password_chars)
            else:
                password = ''.join(random.sample(char_pool, length))
        else:
            if ensure_complexity and required_chars:
                # Start with required characters
                password_chars = required_chars[:]
                # Fill remaining length
                for _ in range(length - len(required_chars)):
                    password_chars.append(secrets.choice(char_pool))
                # Shuffle to randomize positions
                random.shuffle(password_chars)
                password = ''.join(password_chars)
            else:
                # Use secrets module for cryptographically secure random generation
                password = ''.join(secrets.choice(char_pool) for _ in range(length))

        # Save to history if enabled
        settings_used = {
            "length": length,
            "include_uppercase": include_uppercase,
            "include_lowercase": include_lowercase,
            "include_digits": include_digits,
            "include_symbols": include_symbols,
            "unique_chars": unique_chars,
            "exclude_similar": exclude_similar,
            "exclude_ambiguous": exclude_ambiguous,
            "custom_symbols": custom_symbols,
            "ensure_complexity": ensure_complexity
        }
        self.save_to_history(password, settings_used)

        return password
    
    def generate_multiple_passwords(self, count=5, **kwargs):
        """Generate multiple passwords with same criteria"""
        return [self.generate_password(**kwargs) for _ in range(count)]
    
    def check_password_strength(self, password):
        """
        Assess password strength with enhanced analysis

        Returns:
            tuple: (strength_score, feedback, detailed_analysis)
        """
        score = 0
        feedback = []
        analysis = {}

        # Length check
        length = len(password)
        analysis['length'] = length
        if length >= 16:
            score += 3
            analysis['length_score'] = 3
        elif length >= 12:
            score += 2
            analysis['length_score'] = 2
        elif length >= 8:
            score += 1
            analysis['length_score'] = 1
        else:
            feedback.append("Use at least 8 characters")
            analysis['length_score'] = 0

        # Character type checks
        has_lower = any(c.islower() for c in password)
        has_upper = any(c.isupper() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_symbol = any(c in self.symbols for c in password)

        analysis['has_lowercase'] = has_lower
        analysis['has_uppercase'] = has_upper
        analysis['has_digits'] = has_digit
        analysis['has_symbols'] = has_symbol

        char_types = sum([has_lower, has_upper, has_digit, has_symbol])
        analysis['character_types'] = char_types

        if char_types >= 4:
            score += 3
        elif char_types >= 3:
            score += 2
        elif char_types >= 2:
            score += 1

        if not has_lower:
            feedback.append("Include lowercase letters")
        if not has_upper:
            feedback.append("Include uppercase letters")
        if not has_digit:
            feedback.append("Include numbers")
        if not has_symbol:
            feedback.append("Include symbols")

        # Check for patterns and repetition
        repeated_chars = len(password) - len(set(password))
        analysis['repeated_characters'] = repeated_chars
        if repeated_chars > length * 0.3:
            feedback.append("Reduce repeated characters")
            score -= 1

        # Check for common patterns
        patterns_found = []
        if re.search(r'(.)\1{2,}', password):
            patterns_found.append("consecutive_repeats")
            feedback.append("Avoid consecutive repeated characters")
            score -= 1

        if re.search(r'(012|123|234|345|456|567|678|789|890)', password):
            patterns_found.append("sequential_numbers")
            feedback.append("Avoid sequential numbers")
            score -= 1

        if re.search(r'(abc|bcd|cde|def|efg|fgh|ghi|hij|ijk|jkl|klm|lmn|mno|nop|opq|pqr|qrs|rst|stu|tuv|uvw|vwx|wxy|xyz)', password.lower()):
            patterns_found.append("sequential_letters")
            feedback.append("Avoid sequential letters")
            score -= 1

        analysis['patterns_found'] = patterns_found

        # Entropy calculation (simplified)
        unique_chars = len(set(password))
        if unique_chars > 0:
            entropy = length * (unique_chars / length) * 3.32  # Rough entropy estimate
            analysis['entropy'] = round(entropy, 2)
        else:
            analysis['entropy'] = 0

        # Determine strength
        if score >= 7:
            strength = "Very Strong"
        elif score >= 5:
            strength = "Strong"
        elif score >= 3:
            strength = "Medium"
        elif score >= 1:
            strength = "Weak"
        else:
            strength = "Very Weak"

        analysis['final_score'] = score
        analysis['strength'] = strength

        return strength, feedback, analysis

    def generate_passphrase(self, word_count=4, separator="-", capitalize=True):
        """
        Generate a passphrase using random words

        Args:
            word_count (int): Number of words in passphrase
            separator (str): Character to separate words
            capitalize (bool): Capitalize first letter of each word

        Returns:
            str: Generated passphrase
        """
        # Simple word list for demonstration
        words = [
            "apple", "brave", "chair", "dance", "eagle", "flame", "grace", "house",
            "image", "juice", "knife", "light", "music", "night", "ocean", "peace",
            "quiet", "river", "stone", "table", "under", "voice", "water", "young",
            "zebra", "beach", "cloud", "dream", "earth", "field", "green", "happy",
            "island", "jungle", "magic", "nature", "orange", "planet", "rescue", "smile",
            "travel", "unique", "valley", "wonder", "bright", "castle", "forest", "garden",
            "mountain", "rainbow", "silver", "thunder", "village", "wisdom", "crystal", "freedom"
        ]

        selected_words = [secrets.choice(words) for _ in range(word_count)]

        if capitalize:
            selected_words = [word.capitalize() for word in selected_words]

        # Add some numbers for extra security
        selected_words.append(str(secrets.randbelow(100)))

        return separator.join(selected_words)

    def get_password_history(self, limit=10):
        """Get recent password generation history"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r') as f:
                    history = json.load(f)
                return history[-limit:] if history else []
            return []
        except:
            return []

    def clear_history(self):
        """Clear password generation history"""
        try:
            if os.path.exists(self.history_file):
                os.remove(self.history_file)
            return True
        except:
            return False

class PasswordGeneratorGUI:
    def __init__(self):
        self.generator = PasswordGenerator()
        self.root = tk.Tk()
        self.setup_gui()
        
    def setup_gui(self):
        self.root.title("Enhanced Password Generator")
        self.root.geometry("700x900")
        self.root.resizable(True, True)

        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)  # padx/pady are valid tkinter parameters  # noqa: SC2154

        # Main tab
        main_tab = ttk.Frame(notebook)
        notebook.add(main_tab, text="Password Generator")

        # Settings tab
        settings_tab = ttk.Frame(notebook)
        notebook.add(settings_tab, text="Settings")

        # History tab
        history_tab = ttk.Frame(notebook)
        notebook.add(history_tab, text="History")

        self.setup_main_tab(main_tab)
        self.setup_settings_tab(settings_tab)
        self.setup_history_tab(history_tab)

    def setup_main_tab(self, parent):
        # Main frame
        main_frame = ttk.Frame(parent, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(main_frame, text="Enhanced Password Generator",
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))  # noqa: columnspan is valid Tkinter parameter

        # Password length
        ttk.Label(main_frame, text="Password Length:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.length_var = tk.IntVar(value=self.generator.settings.get("default_length", 12))
        length_spin = ttk.Spinbox(main_frame, from_=4, to=128, textvariable=self.length_var, width=10)
        length_spin.grid(row=1, column=1, sticky=tk.W, pady=5)

        # Character options
        options_frame = ttk.LabelFrame(main_frame, text="Character Options", padding="10")
        options_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)

        self.include_uppercase = tk.BooleanVar(value=self.generator.settings.get("default_uppercase", True))
        self.include_lowercase = tk.BooleanVar(value=self.generator.settings.get("default_lowercase", True))
        self.include_digits = tk.BooleanVar(value=self.generator.settings.get("default_digits", True))
        self.include_symbols = tk.BooleanVar(value=self.generator.settings.get("default_symbols", True))
        self.unique_chars = tk.BooleanVar(value=False)
        self.exclude_similar = tk.BooleanVar(value=self.generator.settings.get("exclude_similar", False))
        self.exclude_ambiguous = tk.BooleanVar(value=self.generator.settings.get("exclude_ambiguous", False))
        self.ensure_complexity = tk.BooleanVar(value=True)

        # Left column
        ttk.Checkbutton(options_frame, text="Uppercase Letters (A-Z)",
                       variable=self.include_uppercase).grid(row=0, column=0, sticky=tk.W, padx=(0, 20))
        ttk.Checkbutton(options_frame, text="Lowercase Letters (a-z)",
                       variable=self.include_lowercase).grid(row=1, column=0, sticky=tk.W, padx=(0, 20))
        ttk.Checkbutton(options_frame, text="Numbers (0-9)",
                       variable=self.include_digits).grid(row=2, column=0, sticky=tk.W, padx=(0, 20))
        ttk.Checkbutton(options_frame, text="Symbols (!@#$...)",
                       variable=self.include_symbols).grid(row=3, column=0, sticky=tk.W, padx=(0, 20))

        # Right column
        ttk.Checkbutton(options_frame, text="Unique Characters Only",
                       variable=self.unique_chars).grid(row=0, column=1, sticky=tk.W)
        ttk.Checkbutton(options_frame, text="Exclude Similar (il1Lo0O)",
                       variable=self.exclude_similar).grid(row=1, column=1, sticky=tk.W)
        ttk.Checkbutton(options_frame, text="Exclude Ambiguous",
                       variable=self.exclude_ambiguous).grid(row=2, column=1, sticky=tk.W)
        ttk.Checkbutton(options_frame, text="Ensure Complexity",
                       variable=self.ensure_complexity).grid(row=3, column=1, sticky=tk.W)

        # Custom symbols
        custom_frame = ttk.LabelFrame(main_frame, text="Custom Symbols", padding="10")
        custom_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)

        ttk.Label(custom_frame, text="Custom symbols (leave empty for default):").grid(row=0, column=0, sticky=tk.W)
        self.custom_symbols_var = tk.StringVar(value=self.generator.settings.get("custom_symbols", ""))
        custom_entry = ttk.Entry(custom_frame, textvariable=self.custom_symbols_var, width=50)
        custom_entry.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # Generate buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=3, pady=20)

        ttk.Button(button_frame, text="Generate Password",
                  command=self.generate_single).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Generate 5 Passwords",
                  command=self.generate_multiple).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Generate Passphrase",
                  command=self.generate_passphrase).pack(side=tk.LEFT, padx=5)

        # Result area
        result_frame = ttk.LabelFrame(main_frame, text="Generated Password(s)", padding="10")
        result_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)

        self.result_text = tk.Text(result_frame, height=8, width=70, wrap=tk.WORD, font=("Courier", 10))
        scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=scrollbar.set)

        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Copy and save buttons
        button_frame2 = ttk.Frame(result_frame)
        button_frame2.grid(row=1, column=0, pady=(10, 0))

        ttk.Button(button_frame2, text="Copy to Clipboard",
                  command=self.copy_to_clipboard).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame2, text="Save to File",
                  command=self.save_to_file).pack(side=tk.LEFT, padx=5)

        # Strength indicator
        self.strength_frame = ttk.LabelFrame(main_frame, text="Password Analysis", padding="10")
        self.strength_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)

        self.strength_label = ttk.Label(self.strength_frame, text="Generate a password to see analysis",
                                       font=("Arial", 10))
        self.strength_label.grid(row=0, column=0, sticky=tk.W)

        # Progress bar for strength
        self.strength_progress = ttk.Progressbar(self.strength_frame, length=300, mode='determinate')
        self.strength_progress.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)

    def setup_settings_tab(self, parent):
        settings_frame = ttk.Frame(parent, padding="20")
        settings_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(settings_frame, text="Default Settings", font=("Arial", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # Default length
        ttk.Label(settings_frame, text="Default Password Length:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.default_length_var = tk.IntVar(value=self.generator.settings.get("default_length", 12))
        ttk.Spinbox(settings_frame, from_=4, to=128, textvariable=self.default_length_var, width=10).grid(row=1, column=1, sticky=tk.W, pady=5)

        # Default character types
        self.default_uppercase_var = tk.BooleanVar(value=self.generator.settings.get("default_uppercase", True))
        self.default_lowercase_var = tk.BooleanVar(value=self.generator.settings.get("default_lowercase", True))
        self.default_digits_var = tk.BooleanVar(value=self.generator.settings.get("default_digits", True))
        self.default_symbols_var = tk.BooleanVar(value=self.generator.settings.get("default_symbols", True))

        ttk.Checkbutton(settings_frame, text="Default: Include Uppercase", variable=self.default_uppercase_var).grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Checkbutton(settings_frame, text="Default: Include Lowercase", variable=self.default_lowercase_var).grid(row=3, column=0, sticky=tk.W, pady=2)
        ttk.Checkbutton(settings_frame, text="Default: Include Digits", variable=self.default_digits_var).grid(row=4, column=0, sticky=tk.W, pady=2)
        ttk.Checkbutton(settings_frame, text="Default: Include Symbols", variable=self.default_symbols_var).grid(row=5, column=0, sticky=tk.W, pady=2)

        # Other settings
        self.save_history_var = tk.BooleanVar(value=self.generator.settings.get("save_history", False))
        ttk.Checkbutton(settings_frame, text="Save Password History", variable=self.save_history_var).grid(row=6, column=0, sticky=tk.W, pady=2)

        # Save settings button
        ttk.Button(settings_frame, text="Save Settings", command=self.save_settings).grid(row=7, column=0, pady=20)

    def setup_history_tab(self, parent):
        history_frame = ttk.Frame(parent, padding="20")
        history_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(history_frame, text="Password Generation History", font=("Arial", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # History list
        self.history_tree = ttk.Treeview(history_frame, columns=("timestamp", "length", "strength"), show="headings", height=15)
        self.history_tree.heading("timestamp", text="Generated")
        self.history_tree.heading("length", text="Length")
        self.history_tree.heading("strength", text="Strength")

        self.history_tree.column("timestamp", width=150)
        self.history_tree.column("length", width=80)
        self.history_tree.column("strength", width=100)

        self.history_tree.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))

        # History scrollbar
        history_scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=history_scrollbar.set)
        history_scrollbar.grid(row=1, column=2, sticky=(tk.N, tk.S))

        # History buttons
        history_button_frame = ttk.Frame(history_frame)
        history_button_frame.grid(row=2, column=0, columnspan=2, pady=10)

        ttk.Button(history_button_frame, text="Refresh History", command=self.refresh_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(history_button_frame, text="Clear History", command=self.clear_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(history_button_frame, text="Export History", command=self.export_history).pack(side=tk.LEFT, padx=5)
        
    def generate_single(self):
        try:
            password = self.generator.generate_password(
                length=self.length_var.get(),
                include_uppercase=self.include_uppercase.get(),
                include_lowercase=self.include_lowercase.get(),
                include_digits=self.include_digits.get(),
                include_symbols=self.include_symbols.get(),
                unique_chars=self.unique_chars.get(),
                exclude_similar=self.exclude_similar.get(),
                exclude_ambiguous=self.exclude_ambiguous.get(),
                custom_symbols=self.custom_symbols_var.get(),
                ensure_complexity=self.ensure_complexity.get()
            )

            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, password)

            # Show enhanced strength analysis
            strength, feedback, analysis = self.generator.check_password_strength(password)

            # Update strength display
            strength_text = f"Strength: {strength} (Score: {analysis['final_score']}/10)"
            if analysis.get('entropy'):
                strength_text += f"\nEntropy: {analysis['entropy']} bits"
            if feedback:
                strength_text += f"\nSuggestions: {', '.join(feedback[:3])}"  # Show max 3 suggestions

            self.strength_label.config(text=strength_text)

            # Update progress bar
            progress_value = min(100, (analysis['final_score'] / 10) * 100)
            self.strength_progress['value'] = progress_value

            # Refresh history if on history tab
            self.refresh_history()

        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def generate_multiple(self):
        try:
            passwords = self.generator.generate_multiple_passwords(
                count=5,
                length=self.length_var.get(),
                include_uppercase=self.include_uppercase.get(),
                include_lowercase=self.include_lowercase.get(),
                include_digits=self.include_digits.get(),
                include_symbols=self.include_symbols.get(),
                unique_chars=self.unique_chars.get(),
                exclude_similar=self.exclude_similar.get(),
                exclude_ambiguous=self.exclude_ambiguous.get(),
                custom_symbols=self.custom_symbols_var.get(),
                ensure_complexity=self.ensure_complexity.get()
            )

            self.result_text.delete(1.0, tk.END)
            for i, password in enumerate(passwords, 1):
                strength, _, analysis = self.generator.check_password_strength(password)
                self.result_text.insert(tk.END, f"{i}. {password} [{strength}]\n")

            # Show strength of first password
            strength, feedback, analysis = self.generator.check_password_strength(passwords[0])
            strength_text = f"Analysis (first password): {strength} (Score: {analysis['final_score']}/10)"
            if analysis.get('entropy'):
                strength_text += f"\nEntropy: {analysis['entropy']} bits"
            if feedback:
                strength_text += f"\nSuggestions: {', '.join(feedback[:3])}"

            self.strength_label.config(text=strength_text)

            # Update progress bar
            progress_value = min(100, (analysis['final_score'] / 10) * 100)
            self.strength_progress['value'] = progress_value

            # Refresh history
            self.refresh_history()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def generate_passphrase(self):
        try:
            passphrase = self.generator.generate_passphrase(
                word_count=4,
                separator="-",
                capitalize=True
            )

            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, passphrase)

            # Show strength analysis
            strength, feedback, analysis = self.generator.check_password_strength(passphrase)
            strength_text = f"Passphrase Strength: {strength} (Score: {analysis['final_score']}/10)"
            if analysis.get('entropy'):
                strength_text += f"\nEntropy: {analysis['entropy']} bits"
            if feedback:
                strength_text += f"\nSuggestions: {', '.join(feedback[:3])}"

            self.strength_label.config(text=strength_text)

            # Update progress bar
            progress_value = min(100, (analysis['final_score'] / 10) * 100)
            self.strength_progress['value'] = progress_value

        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def copy_to_clipboard(self):
        content = self.result_text.get(1.0, tk.END).strip()
        if content:
            self.root.clipboard_clear()
            self.root.clipboard_append(content)
            messagebox.showinfo("Copied", "Password(s) copied to clipboard!")
        else:
            messagebox.showwarning("No Content", "No password to copy!")

    def save_to_file(self):
        content = self.result_text.get(1.0, tk.END).strip()
        if content:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            if filename:
                try:
                    with open(filename, 'w') as f:
                        f.write(content)
                    messagebox.showinfo("Saved", f"Password(s) saved to {filename}")
                except Exception as e:
                    messagebox.showerror("Error", f"Could not save file: {e}")
        else:
            messagebox.showwarning("No Content", "No password to save!")

    def save_settings(self):
        try:
            self.generator.settings.update({
                "default_length": self.default_length_var.get(),
                "default_uppercase": self.default_uppercase_var.get(),
                "default_lowercase": self.default_lowercase_var.get(),
                "default_digits": self.default_digits_var.get(),
                "default_symbols": self.default_symbols_var.get(),
                "save_history": self.save_history_var.get()
            })
            self.generator.save_settings()
            messagebox.showinfo("Settings", "Settings saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save settings: {e}")

    def refresh_history(self):
        try:
            # Clear existing items
            for item in self.history_tree.get_children():
                self.history_tree.delete(item)

            # Load history
            history = self.generator.get_password_history(50)  # Get last 50 entries

            for entry in reversed(history):  # Show newest first
                timestamp = entry.get('timestamp', '')
                if timestamp:
                    # Format timestamp
                    try:
                        dt = datetime.fromisoformat(timestamp)
                        formatted_time = dt.strftime("%Y-%m-%d %H:%M")
                    except:
                        formatted_time = timestamp[:16]  # Fallback
                else:
                    formatted_time = "Unknown"

                length = entry.get('length', 0)

                # Get strength if password is available
                password = entry.get('password', '')
                if password:
                    try:
                        strength, _, _ = self.generator.check_password_strength(password)
                    except:
                        strength = "Unknown"
                else:
                    strength = "Unknown"

                self.history_tree.insert('', 'end', values=(formatted_time, length, strength))

        except Exception as e:
            print(f"Error refreshing history: {e}")  # Debug print

    def clear_history(self):
        if messagebox.askyesno("Clear History", "Are you sure you want to clear all password history?"):
            try:
                self.generator.clear_history()
                self.refresh_history()
                messagebox.showinfo("History", "Password history cleared successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Could not clear history: {e}")

    def export_history(self):
        try:
            history = self.generator.get_password_history(1000)  # Get all history
            if not history:
                messagebox.showwarning("No History", "No password history to export!")
                return

            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")]
            )

            if filename:
                with open(filename, 'w') as f:
                    if filename.endswith('.json'):
                        json.dump(history, f, indent=2)
                    else:
                        for entry in history:
                            timestamp = entry.get('timestamp', 'Unknown')
                            length = entry.get('length', 0)
                            settings = entry.get('settings', {})
                            f.write(f"Timestamp: {timestamp}\n")
                            f.write(f"Length: {length}\n")
                            f.write(f"Settings: {settings}\n")
                            f.write("-" * 50 + "\n")

                messagebox.showinfo("Export", f"History exported to {filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Could not export history: {e}")

    def run(self):
        # Load initial history
        self.refresh_history()
        self.root.mainloop()

def command_line_interface():
    """Enhanced command line interface for password generation"""
    generator = PasswordGenerator()

    print("=== Enhanced Password Generator ===")

    while True:
        print("\nOptions:")
        print("1. Generate single password")
        print("2. Generate multiple passwords")
        print("3. Generate passphrase")
        print("4. View password history")
        print("5. Settings")
        print("6. Exit")

        choice = input("\nChoose an option (1-6): ").strip()

        if choice == '6':
            print("Goodbye!")
            break
        elif choice == '4':
            # Show history
            history = generator.get_password_history(10)
            if history:
                print("\nRecent password history:")
                for i, entry in enumerate(reversed(history), 1):
                    timestamp = entry.get('timestamp', 'Unknown')
                    length = entry.get('length', 0)
                    print(f"{i}. Generated: {timestamp[:19]} | Length: {length}")
            else:
                print("No password history found.")
        elif choice == '5':
            # Settings
            print(f"\nCurrent settings:")
            print(f"Default length: {generator.settings.get('default_length', 12)}")
            print(f"Save history: {generator.settings.get('save_history', False)}")

            if input("Change save history setting? (y/n): ").lower().startswith('y'):
                save_history = input("Save password history? (y/n): ").lower().startswith('y')
                generator.settings['save_history'] = save_history
                generator.save_settings()
                print("Settings saved!")
        elif choice == '3':
            # Generate passphrase
            try:
                word_count = int(input("Number of words (3-8): ") or "4")
                if not 3 <= word_count <= 8:
                    print("Word count must be between 3 and 8")
                    continue

                separator = input("Word separator (default: -): ") or "-"
                capitalize = input("Capitalize words? (y/n): ").lower().startswith('y')

                passphrase = generator.generate_passphrase(
                    word_count=word_count,
                    separator=separator,
                    capitalize=capitalize
                )

                print(f"\nGenerated passphrase: {passphrase}")

                strength, feedback, analysis = generator.check_password_strength(passphrase)
                print(f"Strength: {strength} (Score: {analysis['final_score']}/10)")
                if analysis.get('entropy'):
                    print(f"Entropy: {analysis['entropy']} bits")
                if feedback:
                    print(f"Suggestions: {', '.join(feedback[:3])}")

            except ValueError as e:
                print(f"Error: {e}")
            except Exception as e:
                print(f"An error occurred: {e}")
        elif choice in ['1', '2']:
            try:
                length = int(input("Enter password length (4-128): "))
                if not 4 <= length <= 128:
                    print("Length must be between 4 and 128")
                    continue

                print("\nCharacter types to include:")
                include_uppercase = input("Include uppercase? (y/n): ").lower().startswith('y')
                include_lowercase = input("Include lowercase? (y/n): ").lower().startswith('y')
                include_digits = input("Include digits? (y/n): ").lower().startswith('y')
                include_symbols = input("Include symbols? (y/n): ").lower().startswith('y')

                print("\nAdvanced options:")
                unique_chars = input("Unique characters only? (y/n): ").lower().startswith('y')
                exclude_similar = input("Exclude similar characters (il1Lo0O)? (y/n): ").lower().startswith('y')
                exclude_ambiguous = input("Exclude ambiguous characters? (y/n): ").lower().startswith('y')
                ensure_complexity = input("Ensure complexity? (y/n): ").lower().startswith('y')

                custom_symbols = input("Custom symbols (leave empty for default): ").strip()

                if choice == '1':
                    password = generator.generate_password(
                        length=length,
                        include_uppercase=include_uppercase,
                        include_lowercase=include_lowercase,
                        include_digits=include_digits,
                        include_symbols=include_symbols,
                        unique_chars=unique_chars,
                        exclude_similar=exclude_similar,
                        exclude_ambiguous=exclude_ambiguous,
                        custom_symbols=custom_symbols,
                        ensure_complexity=ensure_complexity
                    )
                    print(f"\nGenerated password: {password}")

                    strength, feedback, analysis = generator.check_password_strength(password)
                    print(f"Strength: {strength} (Score: {analysis['final_score']}/10)")
                    if analysis.get('entropy'):
                        print(f"Entropy: {analysis['entropy']} bits")
                    if feedback:
                        print(f"Suggestions: {', '.join(feedback[:3])}")

                else:  # choice == '2'
                    count = int(input("How many passwords? (1-20): "))
                    if not 1 <= count <= 20:
                        print("Count must be between 1 and 20")
                        continue

                    passwords = generator.generate_multiple_passwords(
                        count=count,
                        length=length,
                        include_uppercase=include_uppercase,
                        include_lowercase=include_lowercase,
                        include_digits=include_digits,
                        include_symbols=include_symbols,
                        unique_chars=unique_chars,
                        exclude_similar=exclude_similar,
                        exclude_ambiguous=exclude_ambiguous,
                        custom_symbols=custom_symbols,
                        ensure_complexity=ensure_complexity
                    )

                    print(f"\nGenerated {count} passwords:")
                    for i, pwd in enumerate(passwords, 1):
                        strength, _, analysis = generator.check_password_strength(pwd)
                        print(f"{i}. {pwd} [{strength}]")

            except ValueError as e:
                print(f"Error: {e}")
            except Exception as e:
                print(f"An error occurred: {e}")
        else:
            print("Invalid choice. Please enter 1-6.")

if __name__ == "__main__":
    print("Choose interface:")
    print("1. Graphical Interface (GUI)")
    print("2. Command Line Interface")
    
    interface_choice = input("Enter choice (1 or 2): ").strip()
    
    if interface_choice == '1':
        try:
            app = PasswordGeneratorGUI()
            app.run()
        except ImportError:
            print("GUI not available. Tkinter not installed.")
            print("Running command line interface instead...")
            command_line_interface()
    else:
        command_line_interface()