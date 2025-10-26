# aa = '申报人'
# bb = '证明人'
# cc = '公司领导'
# dd = '财务'

#如果申请人填写申请单，则填写的申请单还需要他人证明，
# 他人证明后提交给领导，
# 领导通过后给财务，财务审核金额通过后完成给申请人确认，财务确认过后入帐，并且保留申请单
# ，如果领导不通过则返回申请人并且返回驳回意见

from decimal import Decimal, InvalidOperation
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Expense


# 报销单列表（不同角色看到不同内容）
@login_required
def expense_list(request):
    # print(Expense.objects.values_list('status', flat=True).distinct())
    user = request.user

    # 超级用户看到全部
    if user.is_superuser:
        expenses = Expense.objects.all()
    else:
        # 申请人看到自己的所有申请
        applicant_expenses = Expense.objects.filter(applicant=user)

        # 证明人待办（status=submitted）
        verifier_expenses = Expense.objects.filter(status='submitted')

        # 领导待办（status=verified）
        # status=leader_review
        leader_expenses = Expense.objects.filter(status='leader_review')

        # 财务待办（status=approved）
        # finance_expenses = Expense.objects.filter(status='approve')
        finance_expenses = Expense.objects.filter(status__in=['approved','approve'])

        # 根据用户名判断角色
        if user.username.lower().startswith('applicant'):
            expenses = applicant_expenses
        elif user.username.lower().startswith('verifier'):
            expenses = verifier_expenses
        elif user.username.lower().startswith('leader'):
            expenses = leader_expenses
        elif user.username.lower().startswith('finance'):
            expenses = finance_expenses
        else:
            expenses = applicant_expenses  # 默认视为申请人

    return render(request, 'app/expense_list.html', {'expenses': expenses})


# 创建报销申请
@login_required
def create_expense(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        amount_str = request.POST.get('amount', '').strip()
        description = request.POST.get('description', '').strip()

        # 校验
        if not title:
            messages.error(request, '标题不能为空')
            return redirect('create_expense')
        if not amount_str:
            messages.error(request, '金额不能为空')
            return redirect('create_expense')

        try:
            amount = Decimal(amount_str)
        except (InvalidOperation, ValueError):
            messages.error(request, '金额格式不正确，请输入数字')
            return redirect('create_expense')

        if amount <= 0:
            messages.error(request, '金额必须大于 0')
            return redirect('create_expense')

        # 创建报销单
        Expense.objects.create(
            applicant=request.user,
            title=title,
            amount=amount,
            description=description,
            status='submitted'
        )
        messages.success(request, '报销申请已提交，等待证明人审核。')
        return redirect('expense_list')

    return render(request, 'app/create_expense.html')


# 证明人操作
@login_required
def verify_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    if request.method == 'POST':
        expense.status = 'leader_review'
        expense.verifier = request.user
        expense.save()
        messages.success(request, '已证明，等待领导审批。')
        return redirect('expense_list')
    return render(request, 'app/verify.html', {'expense': expense})


# 领导审批
@login_required
def approve_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk)

    if request.method == 'POST':
        action = request.POST.get('action')
        reject_reason = request.POST.get('reject_reason', '').strip()

        if action == 'approve':
            expense.status = 'approve'
            expense.reject_reason = ''  # 清空上次驳回理由
            messages.success(request, '领导已批准，进入财务核准阶段。')

        elif action == 'reject':
            expense.status = 'rejected'
            expense.reject_reason = reject_reason or '领导未填写具体理由'
            messages.warning(request, f'领导已驳回：{expense.reject_reason}')

        expense.save()
        return redirect('expense_list')

    return render(request, 'app/approve.html', {'expense': expense})



# 财务审核
@login_required
def check_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    if request.method == 'POST':
        expense.status = 'checked'
        expense.finance = request.user
        expense.save()
        messages.success(request, '财务审核通过，等待申请人确认。')
        return redirect('expense_list')
    return render(request, 'app/check.html', {'expense': expense})


# 申请人确认
@login_required
def confirm_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    if request.method == 'POST':
        expense.status = 'approved'
        expense.save()
        messages.success(request, '已确认入账，流程完成。')
        return redirect('expense_list')
    return render(request, 'app/confirm.html', {'expense': expense})

# 财务确认入账
@login_required
def finance_confirm_income(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    if request.method == 'POST' and (request.user.username.lower().startswith('finance') or request.user.is_superuser):
        expense.status = 'completed'
        expense.save()
        messages.success(request, '财务已确认入账，流程结束。')
        return redirect('expense_list')
    return redirect('expense_detail', pk=pk)


# 历史记录页面
@login_required
def history_list(request):
    expenses = Expense.objects.filter(applicant=request.user).order_by('-updated_at')
    return render(request, 'app/history.html', {'expenses': expenses})


# 报销详情页
@login_required
def expense_detail(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    return render(request, 'app/expense_detail.html', {'expense': expense})


# 登录/注册/登出
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        confirm = request.POST['confirm']

        if password != confirm:
            messages.error(request, '两次输入的密码不一致！')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, '用户名已存在！')
            return redirect('register')

        User.objects.create_user(username=username, password=password)
        messages.success(request, '注册成功，请登录！')
        return redirect('login')

    return render(request, 'app/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('expense_list')
        else:
            messages.error(request, '用户名或密码错误！')
            return redirect('login')

    return render(request, 'app/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, '您已成功退出登录')
    return redirect('login')
