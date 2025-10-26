from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

# 报销单用户模型
class Expense(models.Model):
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('submitted', '已提交证明人'),
        ('verifying', '证明人处理中'),
        ('leader_review', '领导审批中'),
        ('approved', '等待财务入帐'),
        ('approve', '财务核准金额'),
        ('checked', '等待申请人确认'),
        ('completed', '已入账'),
        ('rejected', '驳回'),
    ]

    applicant = models.ForeignKey(User, related_name='申请人', on_delete=models.CASCADE)
    verifier = models.ForeignKey(User, related_name='证明人', on_delete=models.SET_NULL, null=True, blank=True)
    leader = models.ForeignKey(User, related_name='领导', on_delete=models.SET_NULL, null=True, blank=True)
    finance = models.ForeignKey(User, related_name='财务', on_delete=models.SET_NULL, null=True, blank=True)

    # 标题字段，最大长度100个字符
    title = models.CharField(max_length=100)
    # 金额字段，最大10位数字，其中小数点后2位
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    # 描述字段，文本类型
    description = models.TextField()
    # 状态字段，最大长度20个字符，使用预定义的状态选项，默认为'draft'
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    # 拒绝原因字段，可为空的文本类型
    reject_reason = models.TextField(blank=True, null=True)
    # 创建时间字段，自动设置为记录创建时的时间
    created_at = models.DateTimeField(auto_now_add=True)
    # 更新时间字段，自动更新为记录最后修改的时间
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        """
               返回对象的字符串表示形式
               Returns:
                   str: 格式化的字符串，包含标题和状态显示文本，格式为"标题 (状态)"
               """
        return f"{self.title} ({self.get_status_display()})"

# 查询历史表
class ExpenseHistory(models.Model):
    """
       ExpenseHistory模型类

       用于记录费用的变更历史，包括操作人、操作类型和相关评论等信息

       Attributes:
           # expense: 关联的费用对象，一对多关系，级联删除
           # actor: 操作用户，允许为空，删除时设为空值
           # action: 操作类型描述，最大长度100字符
           # timestamp: 操作时间戳，自动设置为创建时间
           # comment: 操作评论，可为空文本
       """
    expense = models.ForeignKey(Expense, on_delete=models.CASCADE, related_name='histories')
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    comment = models.TextField(blank=True)
    def __str__(self):
        """
               返回费用历史记录的字符串表示

               Returns:
                   str: 格式为"费用标题 - 操作类型"的字符串
               """
        return f"{self.expense.title} - {self.action}"

