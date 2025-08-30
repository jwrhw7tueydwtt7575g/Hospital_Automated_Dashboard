from monitoring_agent import get_monitoring_comparison
import matplotlib.pyplot as plt

if __name__ == "__main__":
    # Simple test: prompt user for months/years
    month1 = int(input("Enter CURRENT stock month number: "))
    year1 = int(input("Enter CURRENT stock year: "))
    month2 = int(input("Enter PREDICTED stock month number: "))
    year2 = int(input("Enter PREDICTED stock year: "))
    result = get_monitoring_comparison(month1, year1, month2, year2)
    if result['error']:
        print(result['error'])
    else:
        print("Items:", result['items'])
        print("Current:", result['current'])
        print("Predicted:", result['predicted'])
        print("Colors:", result['colors'])
        print("Tooltips:", result['tooltips'])
        print("Logs:", result['logs'])
        # Plot
        plt.figure(figsize=(12, 7))
        bars = plt.bar(result['items'], result['current'], color=result['colors'], edgecolor='#222', label='Current Stock', zorder=3)
        plt.plot(result['items'], result['predicted'], color='#1976d2', marker='o', linestyle='dashed', linewidth=2, label='Predicted Stock', zorder=4)
        plt.xticks(rotation=20, ha='center', fontsize=12)
        plt.ylabel('Quantity', fontsize=13)
        plt.title(f'Stock Comparison: {month1}/{year1} (Current) vs {month2}/{year2} (Predicted)', fontsize=15, color='#1976d2', pad=18)
        plt.legend()
        plt.grid(True, linestyle='dotted', color='#b3c6e0', zorder=0)
        for i, bar in enumerate(bars):
            if result['current'][i] < result['predicted'][i]:
                plt.text(bar.get_x() + bar.get_width()/2, result['current'][i]+2, f"Need {result['predicted'][i]-result['current'][i]}", ha='center', va='bottom', color='#e53935', fontweight='bold', fontsize=12)
            else:
                plt.text(bar.get_x() + bar.get_width()/2, result['current'][i]+2, f"+{result['current'][i]-result['predicted'][i]}", ha='center', va='bottom', color='#43a047', fontweight='bold', fontsize=12)
        plt.tight_layout()
        plt.show()
        print("Check your MongoDB Log_Monitoring_agent collection for logs.")
