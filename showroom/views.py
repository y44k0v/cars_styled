from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from django.urls import reverse_lazy
from django.db.models import Q
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Branch, Seller, Car
from .forms  import CarForm, SellerForm, RegisterForm


# ── Public ─────────────────────────────────────────────────────────────────

class LandingView(ListView):
    model               = Branch
    template_name       = 'showroom/landing.html'
    context_object_name = 'branches'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['cars'] = Car.objects.select_related('branch', 'seller').order_by('-id')[:12]
        return ctx


# ── Auth ───────────────────────────────────────────────────────────────────
# LoginView and LogoutView are Django built-ins wired directly in urls.py.
# We only need RegisterView here.

class RegisterView(CreateView):
    form_class    = RegisterForm
    template_name = 'showroom/auth/register.html'
    success_url   = reverse_lazy('landing')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request,
            f'Welcome, {self.object.username}! Your account has been created.')
        return response


# ── Branches ───────────────────────────────────────────────────────────────

class BranchListView(LoginRequiredMixin, ListView):
    model               = Branch
    template_name       = 'showroom/branch_list.html'
    context_object_name = 'branches'


class BranchDetailView(LoginRequiredMixin, DetailView):
    model               = Branch
    template_name       = 'showroom/branch_detail.html'
    context_object_name = 'branch'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['cars']    = self.object.cars.select_related('seller')
        ctx['sellers'] = self.object.sellers.filter(is_active=True)
        messages.info(self.request, f'Viewing {self.object.name} branch.')
        return ctx


# ── Cars ───────────────────────────────────────────────────────────────────

class CarListView(LoginRequiredMixin, ListView):
    model               = Car
    template_name       = 'showroom/car_list.html'
    context_object_name = 'cars'
    queryset            = Car.objects.select_related('branch', 'seller')


class CarCreateView(LoginRequiredMixin, CreateView):
    model         = Car
    form_class    = CarForm
    template_name = 'showroom/car_form.html'
    success_url   = reverse_lazy('car-list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request,
            f'{self.object} has been added to the inventory.')
        return response


class CarUpdateView(LoginRequiredMixin, UpdateView):
    model         = Car
    form_class    = CarForm
    template_name = 'showroom/car_form.html'
    success_url   = reverse_lazy('car-list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.warning(self.request, f'{self.object} has been updated.')
        return response


class CarDeleteView(LoginRequiredMixin, DeleteView):
    model         = Car
    template_name = 'showroom/car_confirm_delete.html'
    success_url   = reverse_lazy('car-list')

    def form_valid(self, form):
        # Capture name BEFORE deletion — self.object won't exist after
        name = str(self.object)
        response = super().form_valid(form)
        messages.error(self.request, f'{name} has been deleted.')
        return response


class CarSearchView(LoginRequiredMixin, ListView):
    model               = Car
    template_name       = 'showroom/partials/car_table.html'
    context_object_name = 'cars'

    def get_queryset(self):
        q  = self.request.GET.get('q', '')
        qs = Car.objects.select_related('branch', 'seller')
        if q:
            qs = qs.filter(
                Q(make__icontains=q)  |
                Q(model__icontains=q) |
                Q(branch__name__icontains=q)
            )
        return qs


class CarInlineDeleteView(LoginRequiredMixin, DeleteView):
    """
    HTMX inline delete — returns an empty 200 response so HTMX removes the row.

    We override delete() instead of form_valid() because DeleteView calls
    get_success_url() before form_valid() runs, and with no success_url set
    it raises ImproperlyConfigured before we ever get a chance to return.
    """
    model = Car

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        name = str(self.object)      # capture before deletion
        self.object.delete()
        messages.error(request, f'{name} has been deleted.')
        return HttpResponse('')      # HTMX swaps this (empty) into the row


# ── Sellers ────────────────────────────────────────────────────────────────

class SellerListView(LoginRequiredMixin, ListView):
    model               = Seller
    template_name       = 'showroom/seller_list.html'
    context_object_name = 'sellers'
    queryset            = Seller.objects.prefetch_related('branches')


class SellerDetailView(LoginRequiredMixin, DetailView):
    model               = Seller
    template_name       = 'showroom/seller_detail.html'
    context_object_name = 'seller'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['cars'] = self.object.cars.select_related('branch')
        messages.info(self.request, f'Viewing seller {self.object}.')
        return ctx


class SellerCreateView(LoginRequiredMixin, CreateView):
    model         = Seller
    form_class    = SellerForm
    template_name = 'showroom/seller_form.html'
    success_url   = reverse_lazy('seller-list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'{self.object} has been added.')
        return response


class SellerUpdateView(LoginRequiredMixin, UpdateView):
    model         = Seller
    form_class    = SellerForm
    template_name = 'showroom/seller_form.html'
    success_url   = reverse_lazy('seller-list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.warning(self.request, f'{self.object} has been updated.')
        return response


class SellerDeleteView(LoginRequiredMixin, DeleteView):
    model         = Seller
    template_name = 'showroom/seller_confirm_delete.html'
    success_url   = reverse_lazy('seller-list')

    def form_valid(self, form):
        name = str(self.object)
        response = super().form_valid(form)
        messages.error(self.request, f'{name} has been deleted.')
        return response


class SellerSearchView(LoginRequiredMixin, ListView):
    model               = Seller
    template_name       = 'showroom/partials/seller_cards.html'
    context_object_name = 'sellers'

    def get_queryset(self):
        q  = self.request.GET.get('q', '')
        qs = Seller.objects.prefetch_related('branches')
        if q:
            qs = qs.filter(
                Q(first_name__icontains=q) |
                Q(last_name__icontains=q)  |
                Q(branches__name__icontains=q)
            ).distinct()
        return qs