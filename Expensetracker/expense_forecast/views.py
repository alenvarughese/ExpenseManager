from django.shortcuts import render
import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from django.utils.timezone import now
from expenses.models import Expense
from django.http import HttpResponse
from django.contrib import messages
import matplotlib.pyplot as plt
import io, base64
from django.contrib.auth.decorators import login_required


# Fetch the data from the Expense model and create the forecast
@login_required
def forecast(request):
    # Fetch the latest 30 expenses for the current user
    expenses = Expense.objects.filter(owner=request.user).order_by('-date')[:30]

    min_expenses = 10
    expense_count = len(expenses)

    # Check if there are enough expenses for forecasting
    if expense_count < min_expenses:
        remaining = min_expenses - expense_count
        expense_word = "expense" if remaining == 1 else "expenses"
        messages.error(
            request,
            f"Not enough expenses to make a forecast. You currently have {expense_count} of {min_expenses} required — please add {remaining} more {expense_word}."
        )
        return render(request, 'expense_forecast/index.html')

    # Create a DataFrame from the expenses
    data = pd.DataFrame({'Date': [expense.date for expense in expenses], 'Expenses': [expense.amount for expense in expenses], 'Category': [expense.category for expense in expenses]})
    data.set_index('Date', inplace=True)

    # Fit ARIMA model
    model = ARIMA(data['Expenses'], order=(5, 1, 0))
    model_fit = model.fit()

    # Forecast next 30 days of expenses starting from the next day
    forecast_steps = 30
    current_date = now().date()
    next_day = current_date + pd.DateOffset(days=1)
    forecast_index = pd.date_range(start=next_day, periods=forecast_steps, freq='D')

    # Predict the future expenses
    forecast = model_fit.forecast(steps=forecast_steps)

    # Create a DataFrame for the forecasted expenses
    forecast_data = pd.DataFrame({'Date': forecast_index, 'Forecasted_Expenses': np.asarray(forecast)})
    
    # Convert the forecast data to a list of dictionaries
    forecast_data_list = forecast_data.reset_index().to_dict(orient='records')

    # Calculate total forecasted expenses
    total_forecasted_expenses = np.sum(forecast)

    # Calculate total forecasted expenses per category
    category_forecasts = data.groupby('Category')['Expenses'].sum().to_dict()

    # Create a plot but save it without displaying it
    plt.figure(figsize=(10, 6))
    plt.plot(data.index, data['Expenses'], label='Previous Expenses')
    plt.plot(forecast_index, forecast, label='Forecasted Expenses', color='red')
    plt.xlabel('Date')
    plt.ylabel('Expenses')
    plt.title('Expense Forecast for Next 30 Days')
    plt.legend()

    # Save the plot to a file without displaying it
    plot_file = io.BytesIO()
    plt.savefig(plot_file, format='png')
    plt.close()
    # Pass the data to the template
    context = {
        'forecast_data': forecast_data_list,
        'plot_data': base64.b64encode(plot_file.getvalue()).decode('ascii'),
        'total_forecasted_expenses': total_forecasted_expenses,
        'category_forecasts': category_forecasts,
    }

    return render(request, 'expense_forecast/index.html', context)
