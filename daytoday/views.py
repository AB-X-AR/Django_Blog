from django.http.response import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from .forms import TodoForm
from .models import Todo
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.core.paginator import Paginator

@login_required   
def home(request):

   incompleted_todos = Todo.objects.filter(user=request.user, status = "IN").order_by('-id')
   completed_todos = Todo.objects.filter(user=request.user , status = "CO").order_by('-id')

   # Paginate Incomplete Todos (10 per page)
   incom_paginator = Paginator(incompleted_todos, 10)
   incom_page_number = request.GET.get('incom_page')
   incom_page_obj = incom_paginator.get_page(incom_page_number)

   # Paginate Complete Todos (10 per page)
   comp_paginator = Paginator(completed_todos, 10)
   comp_page_number = request.GET.get('comp_page')
   comp_page_obj = comp_paginator.get_page(comp_page_number)

   return render(request, 'daytoday/home.html', {'incom': incom_page_obj, 'comptodo': comp_page_obj})


def signup_view(request):
   if request.method == "POST":
      form = UserCreationForm(request.POST)
      if form.is_valid():
         user = form.save()
         login(request, user)
         return redirect('daytoday:home')
   else:
      form = UserCreationForm()
   return render(request, "daytoday/signup.html", {"form":form})

@login_required
def todo_create(request):
   if request.method == 'POST':
      form = TodoForm(request.POST or None)
      if form.is_valid():
         obj = form.save(commit=False)
         obj.user = request.user
         obj.save()
         return redirect('daytoday:home')
   else:
         form = TodoForm()
   return render(request, 'daytoday/todo_add.html', {'form':form})

@login_required
def todo_update(request, pk):
   todo = get_object_or_404(Todo, pk=pk, user=request.user)
   form = TodoForm(request.POST or None, instance=todo)
   if form.is_valid():
      form.save()
      return redirect('daytoday:home')
   return render(request, 'daytoday/edittodo.html', {'form':form, 'todo':todo})

@login_required
def completed_todos(request):
   completed_todos = Todo.objects.filter(user=request.user, status = "CO").order_by('-id')
   return render(request, 'daytoday/completedtodo.html', {'completed_todos':completed_todos})

@login_required
@require_POST
def todo_markcomplete(request, pk):
   todo = get_object_or_404(Todo, pk=pk, user=request.user)
   if todo.status == "IN":

      todo.status = "CO"
      todo.save(update_fields=["status"])
   return redirect('daytoday:home')

@login_required
def todo_markincomplete(request, pk):
   todo = get_object_or_404(Todo, pk=pk, user=request.user)
   if todo.status == "CO":
      todo.status = "IN"
      todo.save(update_fields=["status"])
   return redirect('daytoday:completed_todos')

@login_required
@require_POST
def todo_delete(request, pk):
   todo = get_object_or_404(Todo, pk=pk, user=request.user)
   if request.method == 'POST':
      todo.delete()
      return redirect('daytoday:home')


