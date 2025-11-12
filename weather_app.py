import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import messagebox, filedialog
from matplotlib.dates import DateFormatter, AutoDateLocator

class WeatherAnalyzer:
    REQUIRED_COLUMNS = ["Date", "Temperature", "Humidity", "Rainfall"]

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.data = None
        self._load_data()

    def _load_data(self):
        if not self.filepath or not os.path.exists(self.filepath):
            raise FileNotFoundError(f"CSV file not found: {self.filepath}")
        # Read CSV and parse dates where possible
        try:
            self.data = pd.read_csv(self.filepath)
        except Exception as e:
            raise IOError(f"Failed to read CSV: {e}")

        # Check required columns
        missing = [c for c in self.REQUIRED_COLUMNS if c not in self.data.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        # Parse Date column to datetime and sort
        try:
            self.data['Date'] = pd.to_datetime(self.data['Date'])
        except Exception:
            # If parsing fails, try infer_datetime_format or coerce
            self.data['Date'] = pd.to_datetime(self.data['Date'], errors='coerce')
            if self.data['Date'].isna().all():
                raise ValueError("Unable to parse 'Date' column to datetime.")

        self.data = self.data.sort_values('Date').reset_index(drop=True)

        # Ensure numeric types for numeric columns
        for col in ["Temperature", "Humidity", "Rainfall"]:
            self.data[col] = pd.to_numeric(self.data[col], errors='coerce')

    def basic_info(self):
        """Return summary statistics of the dataset."""
        if self.data is None:
            raise RuntimeError("No data loaded")
        return self.data.describe(include='all')

    def avg_temperature(self):
        if 'Temperature' not in self.data:
            return np.nan
        return float(self.data['Temperature'].mean(skipna=True))

    def avg_humidity(self):
        if 'Humidity' not in self.data:
            return np.nan
        return float(self.data['Humidity'].mean(skipna=True))

    def avg_rainfall(self):
        if 'Rainfall' not in self.data:
            return np.nan
        return float(self.data['Rainfall'].mean(skipna=True))

    def save_summary(self, output_file="weather_report.txt"):
        """Save analysis results to a text file using file handling."""
        if self.data is None:
            raise RuntimeError("No data loaded")
        with open(output_file, "w", encoding="utf-8") as file:
            file.write("WEATHER REPORT\n")
            file.write(f"Source File: {self.filepath}\n\n")
            file.write("Basic Statistical Information:\n")
            file.write(str(self.basic_info()))
            file.write("\n\nAverage Values:\n")
            file.write(f"Average Temperature: {self.avg_temperature():.2f} °C\n")
            file.write(f"Average Humidity: {self.avg_humidity():.2f} %\n")
            file.write(f"Average Rainfall: {self.avg_rainfall():.2f} mm\n")
            file.write("\nReport generated successfully.\n")
        return output_file

    def show_trend(self):
        """Display a line plot showing temperature, humidity, and rainfall trends."""
        if self.data is None:
            raise RuntimeError("No data loaded")
        df = self.data.copy()

        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(df['Date'], df['Temperature'], marker='o', label='Temperature (°C)')
        ax.plot(df['Date'], df['Humidity'], marker='s', label='Humidity (%)')
        ax.plot(df['Date'], df['Rainfall'], marker='^', label='Rainfall (mm)')

        ax.set_xlabel("Date")
        ax.set_ylabel("Values")
        ax.set_title("Weather Trend Over Time")
        ax.legend()
        ax.grid(True)

        # Format date ticks nicely
        locator = AutoDateLocator()
        formatter = DateFormatter("%Y-%m-%d")
        ax.xaxis.set_major_locator(locator)
        ax.xaxis.set_major_formatter(formatter)
        fig.autofmt_xdate(rotation=45)
        plt.tight_layout()
        plt.show()


class WeatherApp:
    def __init__(self, master):
        self.master = master
        master.title("Weather Trend Analyzer")
        master.geometry("420x380")

        self.label = tk.Label(master, text="Weather Trend Analyzer", font=("Arial", 16, "bold"))
        self.label.pack(pady=10)

        # Buttons
        self.load_btn = tk.Button(master, text="Load CSV...", width=20, command=self.load_file)
        self.load_btn.pack(pady=6)

        self.info_btn = tk.Button(master, text="Show Basic Info", width=20, command=self.show_info, state=tk.DISABLED)
        self.info_btn.pack(pady=6)

        self.save_btn = tk.Button(master, text="Save Report to File", width=20, command=self.save_report, state=tk.DISABLED)
        self.save_btn.pack(pady=6)

        self.trend_btn = tk.Button(master, text="Show Weather Trend", width=20, command=self.show_trend, state=tk.DISABLED)
        self.trend_btn.pack(pady=6)

        self.exit_btn = tk.Button(master, text="Exit", width=20, command=master.quit)
        self.exit_btn.pack(pady=10)

        self.analyzer = None

    def load_file(self):
        path = filedialog.askopenfilename(title="Select weather CSV", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not path:
            return
        try:
            self.analyzer = WeatherAnalyzer(path)
            messagebox.showinfo("Success", f"Loaded data from:\n{path}")
            # enable other buttons
            self.info_btn.config(state=tk.NORMAL)
            self.save_btn.config(state=tk.NORMAL)
            self.trend_btn.config(state=tk.NORMAL)
        except Exception as e:
            messagebox.showerror("Error loading file", str(e))
            self.analyzer = None
            self.info_btn.config(state=tk.DISABLED)
            self.save_btn.config(state=tk.DISABLED)
            self.trend_btn.config(state=tk.DISABLED)

    def show_info(self):
        try:
            info = self.analyzer.basic_info()
            # print to console
            print("\n=== Weather Data Summary ===")
            print(info)
            # show small summary in messagebox
            averages = (
                f"Avg Temp: {self.analyzer.avg_temperature():.2f} °C\n"
                f"Avg Humidity: {self.analyzer.avg_humidity():.2f} %\n"
                f"Avg Rainfall: {self.analyzer.avg_rainfall():.2f} mm"
            )
            messagebox.showinfo("Basic Info (averages)", averages)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def save_report(self):
        try:
            if not self.analyzer:
                raise RuntimeError("No data loaded")
            out_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt"), ("All files", "*.*")], title="Save report as")
            if not out_path:
                return
            self.analyzer.save_summary(out_path)
            messagebox.showinfo("Saved", f"Report saved to:\n{out_path}")
        except Exception as e:
            messagebox.showerror("Error saving report", str(e))

    def show_trend(self):
        try:
            self.analyzer.show_trend()
        except Exception as e:
            messagebox.showerror("Error showing trend", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()
