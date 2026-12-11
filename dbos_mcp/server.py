"""DBOS Conductor MCP Server."""

from typing import Any

from mcp.server.mcpserver import MCPServer

from dbos_mcp import client

mcp = MCPServer(
    name="dbos-conductor",
    instructions="""MCP server for DBOS Conductor workflow introspection and management.

Call login first if not authenticated or if receiving auth-related errors.

IMPORTANT: Workflow operations (list_workflows, get_workflow, etc.) only work for applications with status "AVAILABLE". Use list_applications first to check application status.""",
)


@mcp.tool()
async def login() -> dict[str, Any]:
    """Start DBOS Cloud login flow.

    Returns a URL that the user must open in their browser to authenticate.
    After authenticating, call login_complete to finish the login process.

    Returns:
        Dictionary with url to visit and instructions.
    """
    return await client.login()


@mcp.tool()
async def login_complete() -> dict[str, Any]:
    """Complete DBOS Cloud login after authenticating in browser.

    Call this after you have opened the login URL and authenticated.

    Returns:
        Dictionary with userName and organization on success.
    """
    result = await client.login_complete()
    return {
        "message": f"Successfully logged in as {result['userName']}",
        "userName": result["userName"],
        "organization": result["organization"],
    }


@mcp.tool()
async def list_applications(
    workspace: str | None = None,
) -> dict[str, Any]:
    """List all applications registered with DBOS Conductor.

    Args:
        workspace (string, optional): Only list the applications in the workspace of this name (an unknown workspace is an error)

    Returns:
        applications: Array of application objects, each containing:
            - id (string): Unique identifier
            - name (string): Name of the application
            - orgId (string): Organization ID
            - status (string): "AVAILABLE" or "UNAVAILABLE"
            - language (string, optional): Programming language of the application
            - gcTimeThresholdMs (int, optional): Garbage collection time threshold in milliseconds
            - gcRowsThreshold (int, optional): Garbage collection rows threshold (default 1000000)
            - globalTimeoutMs (int, optional): Global workflow timeout in milliseconds
            - executorTimeoutSecs (int): Seconds a disconnected executor can remain before being marked dead and having its workflows recovered (default 60)
            - privateMode (bool): If true, Conductor never loads application data such as workflow inputs/outputs or schedule contexts
            - dbosCloud (bool): Whether the application was provisioned by DBOS Cloud
            - workflowMetricsEnabled (bool): Whether Conductor collects workflow metrics from this application's database
            - workspace (string): Name of the workspace the application is in (empty for a DBOS Cloud application, which is in none)
        count: Number of applications returned
    """
    applications = await client.list_applications(workspace=workspace)
    return {
        "applications": applications,
        "count": len(applications),
    }


@mcp.tool()
async def list_workflows(
    application_name: str,
    workflow_uuids: list[str] | None = None,
    workflow_name: str | list[str] | None = None,
    authenticated_user: str | list[str] | None = None,
    start_time: str | None = None,
    end_time: str | None = None,
    completed_after: str | None = None,
    completed_before: str | None = None,
    dequeued_after: str | None = None,
    dequeued_before: str | None = None,
    status: str | list[str] | None = None,
    application_version: str | list[str] | None = None,
    forked_from: str | list[str] | None = None,
    parent_workflow_id: str | list[str] | None = None,
    queue_name: str | list[str] | None = None,
    limit: int | None = None,
    offset: int | None = None,
    sort_desc: bool | None = None,
    workflow_id_prefix: str | list[str] | None = None,
    load_input: bool | None = None,
    load_output: bool | None = None,
    executor_id: str | list[str] | None = None,
    queues_only: bool | None = None,
    was_forked_from: bool | None = None,
    has_parent: bool | None = None,
    schedule_name: str | list[str] | None = None,
    is_fork: bool | None = None,
    attributes: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """List workflows from DBOS Conductor with optional filters.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_uuids (array of strings, optional): Filter to only these specific workflow IDs
        workflow_name (string or array of strings, optional): Filter by workflow function name
        authenticated_user (string or array of strings, optional): Filter by the user who started the workflow
        start_time (string, optional): Filter workflows created after this time (ISO 8601)
        end_time (string, optional): Filter workflows created before this time (ISO 8601)
        completed_after (string, optional): Filter workflows completed after this time (ISO 8601)
        completed_before (string, optional): Filter workflows completed before this time (ISO 8601)
        dequeued_after (string, optional): Filter workflows dequeued after this time (ISO 8601)
        dequeued_before (string, optional): Filter workflows dequeued before this time (ISO 8601)
        status (string or array of strings, optional): Filter by status; known values are PENDING, SUCCESS, ERROR, CANCELLED, ENQUEUED, DELAYED, SUSPENDED, and MAX_RECOVERY_ATTEMPTS_EXCEEDED (newer DBOS versions may report others)
        application_version (string or array of strings, optional): Filter by application version
        forked_from (string or array of strings, optional): Filter to workflows forked from this workflow ID
        parent_workflow_id (string or array of strings, optional): Filter to child workflows of this parent workflow ID
        queue_name (string or array of strings, optional): Filter by workflow queue name
        limit (int, optional): Maximum number of workflows to return
        offset (int, optional): Number of workflows to skip (for pagination)
        sort_desc (bool, optional): Sort by creation time descending (default: false, ascending)
        workflow_id_prefix (string or array of strings, optional): Filter to workflow IDs starting with this prefix
        load_input (bool, optional): Include workflow input data in response (default: false; always false for private-mode applications)
        load_output (bool, optional): Include workflow output data in response (default: false; always false for private-mode applications)
        executor_id (string or array of strings, optional): Filter by executor ID running the workflow
        queues_only (bool, optional): Only return workflows that are on a queue (default: false)
        was_forked_from (bool, optional): If true, only return workflows that other workflows have been forked from (fork sources). If false, only return workflows that have never been forked from. To find the forks themselves, use is_fork (or forked_from for the forks of specific workflows) instead.
        has_parent (bool, optional): If true, only return child workflows. If false, only return workflows without a parent.
        schedule_name (string or array of strings, optional): Filter to workflows started by these schedules
        is_fork (bool, optional): If true, only return workflows that are forks of another workflow (forkedFrom is set). If false, only return workflows that are not forks. Older DBOS versions do not support this filter; if the application's does not, this tool returns an error, and you can check each workflow's forkedFrom instead.
        attributes (object, optional): Only return workflows whose application-defined attributes contain all of these key/value pairs; other keys are ignored (e.g., {"team": "payments"} matches {"team": "payments", "tier": "gold"}). Not supported by applications whose system database is SQLite.

    Returns:
        workflows: Array of workflow objects, each containing:
            - workflowId (string): The workflow ID
            - status (string): Workflow status; known values are PENDING, SUCCESS, ERROR, CANCELLED, ENQUEUED, DELAYED, SUSPENDED, and MAX_RECOVERY_ATTEMPTS_EXCEEDED (newer DBOS versions may report others)
            - workflowName (string): The name of the workflow function
            - workflowClass (string, optional): The name of the workflow's class, if any
            - workflowConfig (string, optional): The name with which the workflow's class instance was configured, if any
            - user (string, optional): The user who ran the workflow, if specified
            - assumedRole (string, optional): The role with which the workflow ran, if specified
            - roles (string, optional): All roles which the authenticated user could assume (JSON array)
            - input (string, optional): The workflow input, in a human-readable representation (only if load_input=true)
            - output (string, optional): The workflow's output, if any, in a human-readable representation (only if load_output=true)
            - error (string, optional): The error the workflow threw, if any (only if load_output=true; get_workflow always returns it)
            - createdAt (string): Workflow start time (ISO 8601)
            - updatedAt (string): Last time the workflow status was updated (ISO 8601)
            - queueName (string, optional): If this workflow was enqueued, on which queue
            - appVersion (string): The application version on which this workflow was started
            - executorId (string, optional): The executor to most recently execute this workflow
            - timeoutMs (int, optional): The start-to-close timeout of the workflow in ms
            - deadline (string, optional): The deadline of the workflow, computed by adding its timeout to its start time (ISO 8601)
            - deduplicationId (string, optional): Unique ID for deduplication on a queue
            - priority (int): Priority of the workflow on the queue (1-2147483647, lower is higher priority)
            - queuePartitionKey (string, optional): If this workflow is enqueued on a partitioned queue, its partition key
            - forkedFrom (string, optional): If this workflow was forked from another, that workflow's ID
            - parentWorkflowId (string, optional): If this is a child workflow, the ID of the parent workflow that started it
            - dequeuedAt (string, optional): When this workflow was dequeued from its queue (ISO 8601)
            - wasForkedFrom (bool): Whether another workflow has been forked from this one (true on the fork's source, not on the fork itself; a fork has forkedFrom set instead)
            - delayUntil (string, optional): If this workflow has a delayed start, the time until which it is delayed (ISO 8601)
            - completedAt (string, optional): When this workflow completed (ISO 8601)
            - attributes (string, optional): Application-defined attributes attached to the workflow, if any
            - scheduleName (string, optional): If this workflow was started by a schedule, that schedule's name
            - applicationName (string, optional): Name of the application that owns the workflow
        count (int): Number of workflows returned
        application (string): Name of the application queried
    """
    workflows = await client.list_workflows(
        application_name=application_name,
        workflow_uuids=workflow_uuids,
        workflow_name=workflow_name,
        authenticated_user=authenticated_user,
        start_time=start_time,
        end_time=end_time,
        completed_after=completed_after,
        completed_before=completed_before,
        dequeued_after=dequeued_after,
        dequeued_before=dequeued_before,
        status=status,
        application_version=application_version,
        forked_from=forked_from,
        parent_workflow_id=parent_workflow_id,
        queue_name=queue_name,
        limit=limit,
        offset=offset,
        sort_desc=sort_desc,
        workflow_id_prefix=workflow_id_prefix,
        load_input=load_input,
        load_output=load_output,
        executor_id=executor_id,
        queues_only=queues_only,
        was_forked_from=was_forked_from,
        has_parent=has_parent,
        schedule_name=schedule_name,
        is_fork=is_fork,
        attributes=attributes,
    )

    # Conductor passes the search to the application's executor, and DBOS
    # versions that predate isFork ignore it and return every workflow. Any
    # row that contradicts the filter means it was not applied: say so rather
    # than let an unfiltered list read as an answer.
    if is_fork is not None and any(
        bool(w.get("forkedFrom")) != is_fork for w in workflows
    ):
        raise RuntimeError(
            "This application's DBOS version does not support the is_fork filter. "
            "Omit is_fork and check each workflow's forkedFrom field instead, "
            "or use forked_from to find the forks of specific workflows."
        )

    return {
        "workflows": workflows,
        "count": len(workflows),
        "application": application_name,
    }


@mcp.tool()
async def get_workflow(
    application_name: str,
    workflow_id: str,
) -> dict[str, Any]:
    """Get details of a specific workflow from DBOS Conductor.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_id (string, required): ID of the workflow to retrieve

    Returns:
        workflowId (string): The workflow ID
        status (string): Workflow status; known values are PENDING, SUCCESS, ERROR, CANCELLED, ENQUEUED, DELAYED, SUSPENDED, and MAX_RECOVERY_ATTEMPTS_EXCEEDED (newer DBOS versions may report others)
        workflowName (string): The name of the workflow function
        workflowClass (string, optional): The name of the workflow's class, if any
        workflowConfig (string, optional): The name with which the workflow's class instance was configured, if any
        user (string, optional): The user who ran the workflow, if specified
        assumedRole (string, optional): The role with which the workflow ran, if specified
        roles (string, optional): All roles which the authenticated user could assume (JSON array)
        input (string, optional): The workflow input, in a human-readable representation
        output (string, optional): The workflow's output, if any, in a human-readable representation
        error (string, optional): The error the workflow threw, if any
        createdAt (string): Workflow start time (ISO 8601)
        updatedAt (string): Last time the workflow status was updated (ISO 8601)
        queueName (string, optional): If this workflow was enqueued, on which queue
        appVersion (string): The application version on which this workflow was started
        executorId (string, optional): The executor to most recently execute this workflow
        timeoutMs (int, optional): The start-to-close timeout of the workflow in ms
        deadline (string, optional): The deadline of the workflow, computed by adding its timeout to its start time (ISO 8601)
        deduplicationId (string, optional): Unique ID for deduplication on a queue
        priority (int): Priority of the workflow on the queue (1-2147483647, lower is higher priority)
        queuePartitionKey (string, optional): If this workflow is enqueued on a partitioned queue, its partition key
        forkedFrom (string, optional): If this workflow was forked from another, that workflow's ID
        parentWorkflowId (string, optional): If this is a child workflow, the ID of the parent workflow that started it
        dequeuedAt (string, optional): When this workflow was dequeued from its queue (ISO 8601)
        wasForkedFrom (bool): Whether another workflow has been forked from this one (true on the fork's source, not on the fork itself; a fork has forkedFrom set instead)
        delayUntil (string, optional): If this workflow has a delayed start, the time until which it is delayed (ISO 8601)
        completedAt (string, optional): When this workflow completed (ISO 8601)
        attributes (string, optional): Application-defined attributes attached to the workflow, if any
        scheduleName (string, optional): If this workflow was started by a schedule, that schedule's name
        applicationName (string, optional): Name of the application that owns the workflow
    """
    return await client.get_workflow(
        application_name=application_name,
        workflow_id=workflow_id,
    )


@mcp.tool()
async def list_steps(
    application_name: str,
    workflow_id: str,
    limit: int | None = None,
    offset: int | None = None,
) -> dict[str, Any]:
    """Get execution steps for a workflow from DBOS Conductor.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_id (string, required): ID of the workflow
        limit (int, optional): Maximum number of steps to return
        offset (int, optional): Number of steps to skip (for pagination)

    Returns:
        steps: Array of step objects, each containing:
            - stepId (int): The unique ID of the step in the workflow
            - stepName (string): The name of the step
            - output (string, optional): The step's output, if any
            - error (string, optional): The error the step threw, if any
            - childWorkflowId (string, optional): If the step starts or retrieves the result of a workflow, its ID
            - startedAt (string, optional): When this step started (ISO 8601)
            - completedAt (string, optional): When this step completed (ISO 8601)
        count (int): Number of steps returned
        workflow_id (string): The workflow ID queried
    """
    steps = await client.list_steps(
        application_name=application_name,
        workflow_id=workflow_id,
        limit=limit,
        offset=offset,
    )
    return {
        "steps": steps,
        "count": len(steps),
        "workflow_id": workflow_id,
    }


@mcp.tool()
async def list_executors(
    application_name: str,
) -> dict[str, Any]:
    """List executors for an application from DBOS Conductor.

    Executors are running instances of your application connected to Conductor.

    Args:
        application_name (string, required): Name of the DBOS application

    Returns:
        executors: Array of executor objects, each containing:
            - executorId (string): Unique identifier for this executor
            - appId (string): The application ID
            - appVersion (string): Version of the application running on this executor
            - status (string): HEALTHY, DISCONNECTED, or DEAD
            - hostId (string, optional): Host identifier of the executor
            - hostname (string, optional): Hostname of the executor
            - createdAt (string): When this executor first registered with Conductor (ISO 8601)
            - updatedAt (string): When this executor's status last changed (ISO 8601).
            - language (string, optional): Programming language (e.g., "python", "typescript")
            - dbosVersion (string, optional): Version of the DBOS library
            - executorMetadata (object, optional): Arbitrary metadata reported by the executor
            - workflowArchive (bool): Whether the executor serves reads of the application's workflow archive
        count (int): Number of executors returned
        application (string): Name of the application queried
    """
    executors = await client.list_executors(application_name=application_name)
    return {
        "executors": executors,
        "count": len(executors),
        "application": application_name,
    }


@mcp.tool()
async def list_queues(
    application_name: str,
) -> dict[str, Any]:
    """List the queues of an application from DBOS Conductor.

    Shows each queue's concurrency, rate limit, and partition settings. Use this
    to explain why workflows are waiting in the ENQUEUED state: a queue only
    starts as many workflows as its limits allow.

    Args:
        application_name (string, required): Name of the DBOS application

    Returns:
        queues: Array of queue objects, each containing:
            - name (string): Name of the queue
            - concurrency (int, optional): Maximum workflows running at once on the queue across all executors (null: no limit)
            - workerConcurrency (int, optional): Maximum workflows running at once on the queue on a single executor (null: no limit)
            - rateLimitMax (int, optional): Maximum workflows started per rate limit period (null: no rate limit)
            - rateLimitPeriodSecs (number, optional): Length of the rate limit period in seconds
            - priorityEnabled (bool): Whether workflows on the queue are started in priority order
            - partitionQueue (bool): Whether the queue uses the deprecated partitionQueue option, under which concurrency, workerConcurrency, and the rate limit apply per partition
            - partitionConcurrency (int, optional): Maximum workflows running at once within each partition (null: no limit)
            - partitionWorkerConcurrency (int, optional): Maximum workflows running at once within each partition on a single executor (null: no limit)
            - partitionRateLimitMax (int, optional): Maximum workflows started per rate limit period within each partition (null: no limit)
            - partitionRateLimitPeriodSecs (number, optional): Length of the per-partition rate limit period in seconds
            - pollingIntervalSecs (number): How often executors poll the queue for workflows to start, in seconds
            - applicationName (string, optional): Name of the application that owns the queue (null for in-memory queues)
        count (int): Number of queues returned
        application (string): Name of the application queried
    """
    queues = await client.list_queues(application_name=application_name)
    return {
        "queues": queues,
        "count": len(queues),
        "application": application_name,
    }


@mcp.tool()
async def get_queue(
    application_name: str,
    queue_name: str,
) -> dict[str, Any]:
    """Get the settings of a specific queue from DBOS Conductor.

    Args:
        application_name (string, required): Name of the DBOS application
        queue_name (string, required): Name of the queue

    Returns:
        A queue object with the same fields as each queue in list_queues: name,
        concurrency, workerConcurrency, rateLimitMax, rateLimitPeriodSecs,
        priorityEnabled, partitionQueue, partitionConcurrency,
        partitionWorkerConcurrency, partitionRateLimitMax,
        partitionRateLimitPeriodSecs, pollingIntervalSecs, and applicationName.
    """
    return await client.get_queue(
        application_name=application_name,
        queue_name=queue_name,
    )


@mcp.tool()
async def cancel_workflow(
    application_name: str,
    workflow_id: str,
    cancel_children: bool = False,
) -> dict[str, Any]:
    """Cancel a running workflow.

    Sets the workflow status to CANCELLED. The workflow will stop executing
    at the next step boundary.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_id (string, required): ID of the workflow to cancel
        cancel_children (bool, optional): Also cancel child workflows started by this workflow (default: false)

    Returns:
        message (string): Confirmation message
        workflow_id (string): The cancelled workflow ID
    """
    await client.cancel_workflow(
        application_name=application_name,
        workflow_id=workflow_id,
        cancel_children=cancel_children,
    )
    return {
        "message": "Workflow cancelled",
        "workflow_id": workflow_id,
    }


@mcp.tool()
async def resume_workflow(
    application_name: str,
    workflow_id: str,
    queue_name: str | None = None,
) -> dict[str, Any]:
    """Resume a workflow.

    Resumes execution of a workflow that is in CANCELLED state.
    You can also use this on a workflow in the ENQUEUED state to immediately start it, bypassing its queue.
    You cannot resume a workflow in any other state.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_id (string, required): ID of the workflow to resume
        queue_name (string, optional): If provided, enqueue the resumed workflow onto this queue instead of running it immediately

    Returns:
        message (string): Confirmation message
        workflow_id (string): The resumed workflow ID
    """
    await client.resume_workflow(
        application_name=application_name,
        workflow_id=workflow_id,
        queue_name=queue_name,
    )
    return {
        "message": "Workflow resumed",
        "workflow_id": workflow_id,
    }


@mcp.tool()
async def fork_workflow(
    application_name: str,
    workflow_id: str,
    start_step: int,
    application_version: str | None = None,
    new_workflow_id: str | None = None,
    queue_name: str | None = None,
    queue_partition_key: str | None = None,
) -> dict[str, Any]:
    """Fork a workflow from a specific step.

    Creates a new workflow that starts from a specific step of an existing workflow,
    reusing the recorded outputs of all prior steps. Useful for debugging, testing
    fixes, or replaying workflows from a specific point.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_id (string, required): ID of the workflow to fork from
        start_step (int, required): The step number to start from (use list_steps to find step IDs)
        application_version (string, optional): Application version for the new workflow (defaults to current version)
        new_workflow_id (string, optional): Custom ID for the new workflow (auto-generated if not specified)
        queue_name (string, optional): Enqueue the forked workflow onto this queue instead of running it immediately
        queue_partition_key (string, optional): Partition key for the queue

    Returns:
        workflow_id (string): The ID of the newly created forked workflow
        forked_from (string): The ID of the original workflow
        start_step (int): The step number the fork starts from
    """
    result = await client.fork_workflow(
        application_name=application_name,
        workflow_id=workflow_id,
        start_step=start_step,
        application_version=application_version,
        new_workflow_id=new_workflow_id,
        queue_name=queue_name,
        queue_partition_key=queue_partition_key,
    )
    return {
        "workflow_id": result.get("workflowId"),
        "forked_from": workflow_id,
        "start_step": start_step,
    }


@mcp.tool()
async def rewind_workflow(
    application_name: str,
    workflow_id: str,
    start_step: int | None = None,
    application_version: str | None = None,
    queue_name: str | None = None,
    queue_partition_key: str | None = None,
) -> dict[str, Any]:
    """Rewind a workflow in place, re-running it from a specific step.

    Unlike fork_workflow, which starts a new workflow with a new ID, rewind
    re-runs the SAME workflow under its own ID. It keeps the recorded outputs
    of the steps before start_step and DISCARDS the recorded history from
    start_step on, which cannot be recovered. Without start_step the workflow
    re-runs from its first step and its whole history is discarded. Prefer
    fork_workflow when the original execution should be kept.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_id (string, required): ID of the workflow to rewind
        start_step (int, optional): The step number to rewind to (use list_steps to find step IDs). Defaults to the workflow's first step.
        application_version (string, optional): Application version to re-run the workflow under. Defaults to the version it already ran on, which only an executor still running that version will pick up.
        queue_name (string, optional): Queue to run the rewound workflow on
        queue_partition_key (string, optional): Partition key for the queue

    Returns:
        message (string): Confirmation message
        workflow_id (string): The rewound workflow ID (unchanged)
        start_step (int, optional): The step number the workflow was rewound to, if given
    """
    await client.rewind_workflow(
        application_name=application_name,
        workflow_id=workflow_id,
        start_step=start_step,
        application_version=application_version,
        queue_name=queue_name,
        queue_partition_key=queue_partition_key,
    )
    return {
        "message": "Workflow rewound",
        "workflow_id": workflow_id,
        "start_step": start_step,
    }


@mcp.tool()
async def bulk_cancel_workflows(
    application_name: str,
    workflow_ids: list[str],
    cancel_children: bool = False,
) -> dict[str, Any]:
    """Cancel multiple workflows at once.

    Sets each workflow's status to CANCELLED. Each workflow will stop executing
    at its next step boundary.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_ids (array of strings, required): IDs of the workflows to cancel
        cancel_children (bool, optional): Also cancel child workflows started by these workflows (default: false)

    Returns:
        message (string): Confirmation message
        count (int): Number of workflows cancelled
    """
    await client.bulk_cancel_workflows(
        application_name=application_name,
        workflow_ids=workflow_ids,
        cancel_children=cancel_children,
    )
    return {
        "message": f"Cancelled {len(workflow_ids)} workflows",
        "count": len(workflow_ids),
    }


@mcp.tool()
async def bulk_resume_workflows(
    application_name: str,
    workflow_ids: list[str],
    queue_name: str | None = None,
) -> dict[str, Any]:
    """Resume multiple workflows at once.

    Resumes execution of workflows that are in CANCELLED state.
    You can also use this on workflows in ENQUEUED state to immediately start them, bypassing their queue.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_ids (array of strings, required): IDs of the workflows to resume
        queue_name (string, optional): If provided, enqueue the resumed workflows onto this queue instead of running them immediately

    Returns:
        message (string): Confirmation message
        count (int): Number of workflows resumed
    """
    await client.bulk_resume_workflows(
        application_name=application_name,
        workflow_ids=workflow_ids,
        queue_name=queue_name,
    )
    return {
        "message": f"Resumed {len(workflow_ids)} workflows",
        "count": len(workflow_ids),
    }


@mcp.tool()
async def bulk_delete_workflows(
    application_name: str,
    workflow_ids: list[str],
    delete_children: bool = False,
) -> dict[str, Any]:
    """Delete multiple workflows at once.

    Permanently deletes the workflows and their execution history.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_ids (array of strings, required): IDs of the workflows to delete
        delete_children (bool, optional): Also delete child workflows started by these workflows (default: false)

    Returns:
        message (string): Confirmation message
        count (int): Number of workflows deleted
    """
    await client.bulk_delete_workflows(
        application_name=application_name,
        workflow_ids=workflow_ids,
        delete_children=delete_children,
    )
    return {
        "message": f"Deleted {len(workflow_ids)} workflows",
        "count": len(workflow_ids),
    }


@mcp.tool()
async def fork_from_failure(
    application_name: str,
    workflow_ids: list[str],
    application_version: str | None = None,
    queue_name: str | None = None,
    queue_partition_key: str | None = None,
    from_last_failure: bool = False,
    from_last_step: bool = False,
    from_step: int | None = None,
    from_step_name: str | None = None,
) -> dict[str, Any]:
    """Fork multiple failed workflows from a specific point.

    Creates new workflows that re-execute from a chosen point, reusing the
    recorded outputs of all prior steps. Useful for retrying a batch of failed
    workflows after deploying a fix.

    IMPORTANT: You must set exactly one of from_last_failure, from_last_step, from_step, or from_step_name.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_ids (array of strings, required): IDs of the workflows to fork
        application_version (string, optional): Application version for the new workflows (defaults to current version)
        queue_name (string, optional): Enqueue the forked workflows onto this queue
        queue_partition_key (string, optional): Partition key for the queue
        from_last_failure (bool, optional): Fork from the last failed step (default: false)
        from_last_step (bool, optional): Fork from the last executed step (default: false)
        from_step (int, optional): Fork from this specific step number
        from_step_name (string, optional): Fork from the step with this function name

    Returns:
        workflow_ids (array of strings): IDs of the newly created forked workflows
        count (int): Number of workflows forked
    """
    new_ids = await client.fork_from_failure(
        application_name=application_name,
        workflow_ids=workflow_ids,
        application_version=application_version,
        queue_name=queue_name,
        queue_partition_key=queue_partition_key,
        from_last_failure=from_last_failure,
        from_last_step=from_last_step,
        from_step=from_step,
        from_step_name=from_step_name,
    )
    return {
        "workflow_ids": new_ids,
        "count": len(new_ids),
    }


@mcp.tool()
async def bulk_rewind_workflows(
    application_name: str,
    workflow_ids: list[str],
    application_version: str | None = None,
    queue_name: str | None = None,
    queue_partition_key: str | None = None,
    from_last_failure: bool = False,
    from_last_step: bool = False,
    from_step: int | None = None,
    from_step_name: str | None = None,
) -> dict[str, Any]:
    """Rewind multiple workflows in place, re-running each from a chosen point.

    Unlike fork_from_failure, which starts new workflows with new IDs, rewind
    re-runs the SAME workflows under their own IDs, DISCARDING each one's
    recorded history from the chosen step on, which cannot be recovered.
    Prefer fork_from_failure when the original executions should be kept.

    All or nothing: if any listed workflow is unfinished, does not exist, or
    lacks the named step, none is rewound. Requires a recent DBOS version on
    the application's executors; older versions reject it with "Unknown
    message type" (use rewind_workflow on each workflow instead).

    IMPORTANT: You must set exactly one of from_last_failure, from_last_step, from_step, or from_step_name.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_ids (array of strings, required): IDs of the workflows to rewind
        application_version (string, optional): Application version to re-run the workflows under (defaults to each workflow's own version)
        queue_name (string, optional): Queue to run the rewound workflows on (defaults to each workflow's own queue)
        queue_partition_key (string, optional): Partition key for the queue (defaults to each workflow's own partition key)
        from_last_failure (bool, optional): Rewind each workflow from its own last failed step, or its last step if none failed (default: false)
        from_last_step (bool, optional): Rewind each workflow from its own last step (default: false)
        from_step (int, optional): Rewind every workflow from this step number; 0 means the beginning
        from_step_name (string, optional): Rewind every workflow from the last occurrence of the step with this name

    Returns:
        message (string): Confirmation message
        count (int): Number of workflows rewound
    """
    await client.bulk_rewind_workflows(
        application_name=application_name,
        workflow_ids=workflow_ids,
        application_version=application_version,
        queue_name=queue_name,
        queue_partition_key=queue_partition_key,
        from_last_failure=from_last_failure,
        from_last_step=from_last_step,
        from_step=from_step,
        from_step_name=from_step_name,
    )
    return {
        "message": f"Rewound {len(workflow_ids)} workflows",
        "count": len(workflow_ids),
    }


@mcp.tool()
async def delete_workflow(
    application_name: str,
    workflow_id: str,
    delete_children: bool = False,
) -> dict[str, Any]:
    """Delete a workflow from DBOS Conductor.

    Permanently deletes a workflow and its execution history.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_id (string, required): ID of the workflow to delete
        delete_children (bool, optional): Also delete child workflows started by this workflow (default: false)

    Returns:
        message (string): Confirmation message
        workflow_id (string): The deleted workflow ID
    """
    await client.delete_workflow(
        application_name=application_name,
        workflow_id=workflow_id,
        delete_children=delete_children,
    )
    return {
        "message": "Workflow deleted",
        "workflow_id": workflow_id,
    }


@mcp.tool()
async def get_workflow_aggregates(
    application_name: str,
    group_by_status: bool = False,
    group_by_name: bool = False,
    group_by_queue_name: bool = False,
    group_by_executor_id: bool = False,
    group_by_application_version: bool = False,
    group_by_application_name: bool = False,
    select_count: bool = False,
    select_min_created_at: bool = False,
    select_max_queue_wait_ms: bool = False,
    select_max_total_latency_ms: bool = False,
    status: str | list[str] | None = None,
    start_time: str | None = None,
    end_time: str | None = None,
    completed_after: str | None = None,
    completed_before: str | None = None,
    dequeued_after: str | None = None,
    dequeued_before: str | None = None,
    name: str | list[str] | None = None,
    app_version: str | list[str] | None = None,
    executor_id: str | list[str] | None = None,
    queue_name: str | list[str] | None = None,
    workflow_id_prefix: str | list[str] | None = None,
    time_bucket_size_ms: int | None = None,
    schedule_name: str | list[str] | None = None,
    workflow_uuids: list[str] | None = None,
    authenticated_user: str | list[str] | None = None,
    forked_from: str | list[str] | None = None,
    parent_workflow_id: str | list[str] | None = None,
    has_parent: bool | None = None,
    was_forked_from: bool | None = None,
    is_fork: bool | None = None,
    attributes: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Get workflow aggregate metrics from DBOS Conductor.

    Returns workflow aggregates grouped by one or more dimensions. Useful for
    dashboards and understanding workflow status at a glance (e.g., "how many
    workflows failed today?", "how many workflows are pending per queue?",
    "what's the worst queue-wait time per workflow name?").

    Select at least one select_* flag to populate aggregate values. At least
    one group_by_* flag is mandatory to break the results down by dimension;
    a query with no group_by_* will fail.

    Args:
        application_name (string, required): Name of the DBOS application
        group_by_status (bool, optional): Group results by workflow status (default: false)
        group_by_name (bool, optional): Group results by workflow name (default: false)
        group_by_queue_name (bool, optional): Group results by queue name (default: false)
        group_by_executor_id (bool, optional): Group results by executor ID (default: false)
        group_by_application_version (bool, optional): Group results by application version (default: false)
        group_by_application_name (bool, optional): Group results by application name (default: false)
        select_count (bool, optional): Include count of workflows in each group (default: false)
        select_min_created_at (bool, optional): Include earliest creation time (ISO 8601) in each group (default: false)
        select_max_queue_wait_ms (bool, optional): Include max queue wait time (ms) in each group (default: false)
        select_max_total_latency_ms (bool, optional): Include max end-to-end latency (ms) in each group (default: false)
        status (string or array of strings, optional): Filter to these statuses before aggregating
        start_time (string, optional): Filter workflows created after this time (ISO 8601)
        end_time (string, optional): Filter workflows created before this time (ISO 8601)
        completed_after (string, optional): Filter workflows completed after this time (ISO 8601)
        completed_before (string, optional): Filter workflows completed before this time (ISO 8601)
        dequeued_after (string, optional): Filter workflows dequeued after this time (ISO 8601)
        dequeued_before (string, optional): Filter workflows dequeued before this time (ISO 8601)
        name (string or array of strings, optional): Filter to these workflow names before aggregating
        app_version (string or array of strings, optional): Filter to these application versions
        executor_id (string or array of strings, optional): Filter to these executor IDs
        queue_name (string or array of strings, optional): Filter to these queue names
        workflow_id_prefix (string or array of strings, optional): Filter to workflow IDs starting with these prefixes
        time_bucket_size_ms (int, optional): Bucket aggregates into time windows of this many milliseconds
        schedule_name (string or array of strings, optional): Filter to workflows started by these schedules
        workflow_uuids (array of strings, optional): Filter to only these specific workflow IDs
        authenticated_user (string or array of strings, optional): Filter by the user who started the workflow
        forked_from (string or array of strings, optional): Filter to workflows forked from these workflow IDs
        parent_workflow_id (string or array of strings, optional): Filter to child workflows of these parent workflow IDs
        has_parent (bool, optional): If true, only aggregate child workflows. If false, only workflows without a parent.
        was_forked_from (bool, optional): If true, only aggregate workflows that other workflows have been forked from (fork sources). If false, only workflows never forked from.
        is_fork (bool, optional): If true, only aggregate workflows that are forks of another workflow. If false, only workflows that are not forks. Older DBOS versions ignore this filter and aggregate all workflows; check that list_workflows accepts is_fork for this application before relying on it.
        attributes (object, optional): Only aggregate workflows whose application-defined attributes contain all of these key/value pairs; other keys are ignored. Not supported by applications whose system database is SQLite.

    Returns:
        aggregates: Array of aggregate objects, each containing:
            - group (object): Map of dimension names to values. Keys are snake_case:
              status, name, queue_name, executor_id, application_version, application_name
              (e.g., {"status": "ERROR", "name": "processOrder"}). If time_bucket_size_ms
              is set, each group also carries a time_bucket key whose value is the bucket's
              start time as Unix epoch milliseconds (a string), not ISO 8601.
            - count (int, optional): Number of workflows matching this group (if select_count)
            - minCreatedAt (string, optional): Earliest creation time, ISO 8601 (if select_min_created_at)
            - maxQueueWaitMs (int, optional): Max queue wait time in ms (if select_max_queue_wait_ms)
            - maxTotalLatencyMs (int, optional): Max end-to-end latency in ms (if select_max_total_latency_ms)
        application (string): Name of the application queried
    """
    aggregates = await client.get_workflow_aggregates(
        application_name=application_name,
        group_by_status=group_by_status,
        group_by_name=group_by_name,
        group_by_queue_name=group_by_queue_name,
        group_by_executor_id=group_by_executor_id,
        group_by_application_version=group_by_application_version,
        group_by_application_name=group_by_application_name,
        select_count=select_count,
        select_min_created_at=select_min_created_at,
        select_max_queue_wait_ms=select_max_queue_wait_ms,
        select_max_total_latency_ms=select_max_total_latency_ms,
        status=status,
        start_time=start_time,
        end_time=end_time,
        completed_after=completed_after,
        completed_before=completed_before,
        dequeued_after=dequeued_after,
        dequeued_before=dequeued_before,
        name=name,
        app_version=app_version,
        executor_id=executor_id,
        queue_name=queue_name,
        workflow_id_prefix=workflow_id_prefix,
        time_bucket_size_ms=time_bucket_size_ms,
        schedule_name=schedule_name,
        workflow_uuids=workflow_uuids,
        authenticated_user=authenticated_user,
        forked_from=forked_from,
        parent_workflow_id=parent_workflow_id,
        has_parent=has_parent,
        was_forked_from=was_forked_from,
        is_fork=is_fork,
        attributes=attributes,
    )
    return {
        "aggregates": aggregates,
        "application": application_name,
    }


@mcp.tool()
async def get_workflow_events(
    application_name: str,
    workflow_id: str,
) -> dict[str, Any]:
    """Get events published by a workflow from DBOS Conductor.

    Events are OUTBOUND: a workflow publishes them about its own state or
    progress via setEvent, and anything holding the workflow ID (another
    workflow, an HTTP handler, a client) reads them via getEvent. A workflow
    that never received anything can still have events.

    To see messages sent TO a workflow, use get_workflow_notifications instead;
    for series of values a workflow streamed, use get_workflow_streams.

    Each event has a string key and a value.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_id (string, required): ID of the workflow

    Returns:
        events: Array of event objects, each containing:
            - key (string): The event key
            - value (string): The event value, in a human-readable representation
        count (int): Number of events returned
        workflow_id (string): The workflow ID queried
    """
    events = await client.get_workflow_events(
        application_name=application_name,
        workflow_id=workflow_id,
    )
    return {
        "events": events,
        "count": len(events),
        "workflow_id": workflow_id,
    }


@mcp.tool()
async def get_workflow_notifications(
    application_name: str,
    workflow_id: str,
) -> dict[str, Any]:
    """Get notifications received by a workflow from DBOS Conductor.

    Notifications are INBOUND: another party sends a message to this workflow
    on a topic via send, and the workflow consumes it via recv. This is the
    tool to use for "what did this workflow receive?" — for what a workflow
    published about itself, use get_workflow_events instead.

    Unlike events, multiple notifications can be sent on the same topic.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_id (string, required): ID of the workflow

    Returns:
        notifications: Array of notification objects, each containing:
            - topic (string, optional): The notification topic
            - message (string): The notification message, in a human-readable representation
            - createdAt (string): When the notification was sent (ISO 8601)
            - consumed (bool): Whether the notification has been consumed by the workflow
        count (int): Number of notifications returned
        workflow_id (string): The workflow ID queried
    """
    notifications = await client.get_workflow_notifications(
        application_name=application_name,
        workflow_id=workflow_id,
    )
    return {
        "notifications": notifications,
        "count": len(notifications),
        "workflow_id": workflow_id,
    }


@mcp.tool()
async def get_workflow_streams(
    application_name: str,
    workflow_id: str,
) -> dict[str, Any]:
    """Get the streams a workflow has written, from DBOS Conductor.

    Streams are OUTBOUND, like events, but a stream is an ordered series of
    values under one key rather than a single value: the workflow appends to it
    via writeStream, and anything holding the workflow ID reads the values as
    they arrive via readStream. Use this to see, for example, the progress
    updates or partial results a workflow streamed.

    Args:
        application_name (string, required): Name of the DBOS application
        workflow_id (string, required): ID of the workflow

    Returns:
        streams: Array of stream objects, each containing:
            - key (string): The stream key
            - values (array of strings): The values written to the stream, in order, each in a human-readable representation
        count (int): Number of streams returned
        workflow_id (string): The workflow ID queried
    """
    streams = await client.get_workflow_streams(
        application_name=application_name,
        workflow_id=workflow_id,
    )
    return {
        "streams": streams,
        "count": len(streams),
        "workflow_id": workflow_id,
    }


@mcp.tool()
async def list_schedules(
    application_name: str,
    status: str | None = None,
    workflow_name: str | None = None,
    schedule_name_prefix: str | None = None,
) -> dict[str, Any]:
    """List schedules for an application from DBOS Conductor.

    Schedules automatically trigger workflows on a cron-based schedule.

    Args:
        application_name (string, required): Name of the DBOS application
        status (string, optional): Filter by schedule status (e.g., "ACTIVE", "PAUSED")
        workflow_name (string, optional): Filter by the workflow function the schedule triggers
        schedule_name_prefix (string, optional): Filter by schedule name prefix

    Returns:
        schedules: Array of schedule objects, each containing:
            - scheduleId (string): Unique identifier
            - scheduleName (string): Name of the schedule
            - workflowName (string): The workflow function this schedule triggers
            - workflowClass (string, optional): The workflow's class name, if any
            - cronExpression (string): Cron expression defining the schedule
            - status (string): Schedule status; known values are "ACTIVE" and "PAUSED" (newer DBOS versions may report others)
            - context (string, optional): Schedule context, in a human-readable representation (omitted for private-mode applications)
            - lastFiredAt (string, optional): When the schedule last triggered (ISO 8601)
            - automaticBackfill (bool): Whether missed runs are automatically backfilled
            - cronTimezone (string, optional): Timezone for the cron expression
            - applicationName (string, optional): Name of the application that owns the schedule
        count (int): Number of schedules returned
        application (string): Name of the application queried
    """
    schedules = await client.list_schedules(
        application_name=application_name,
        status=status,
        workflow_name=workflow_name,
        schedule_name_prefix=schedule_name_prefix,
    )
    return {
        "schedules": schedules,
        "count": len(schedules),
        "application": application_name,
    }


@mcp.tool()
async def get_schedule(
    application_name: str,
    schedule_name: str,
) -> dict[str, Any]:
    """Get details of a specific schedule from DBOS Conductor.

    Args:
        application_name (string, required): Name of the DBOS application
        schedule_name (string, required): Name of the schedule

    Returns:
        scheduleId (string): Unique identifier
        scheduleName (string): Name of the schedule
        workflowName (string): The workflow function this schedule triggers
        workflowClass (string, optional): The workflow's class name, if any
        cronExpression (string): Cron expression defining the schedule
        status (string): Schedule status; known values are "ACTIVE" and "PAUSED" (newer DBOS versions may report others)
        context (string, optional): Schedule context, in a human-readable representation (omitted for private-mode applications)
        lastFiredAt (string, optional): When the schedule last triggered (ISO 8601)
        automaticBackfill (bool): Whether missed runs are automatically backfilled
        cronTimezone (string, optional): Timezone for the cron expression
        applicationName (string, optional): Name of the application that owns the schedule
    """
    return await client.get_schedule(
        application_name=application_name,
        schedule_name=schedule_name,
    )


@mcp.tool()
async def pause_schedule(
    application_name: str,
    schedule_name: str,
) -> dict[str, Any]:
    """Pause a schedule, stopping it from triggering new workflows.

    The schedule can be resumed later with resume_schedule.

    Args:
        application_name (string, required): Name of the DBOS application
        schedule_name (string, required): Name of the schedule to pause

    Returns:
        message (string): Confirmation message
        schedule_name (string): The paused schedule name
    """
    await client.pause_schedule(
        application_name=application_name,
        schedule_name=schedule_name,
    )
    return {
        "message": "Schedule paused",
        "schedule_name": schedule_name,
    }


@mcp.tool()
async def resume_schedule(
    application_name: str,
    schedule_name: str,
) -> dict[str, Any]:
    """Resume a paused schedule, allowing it to trigger workflows again.

    Args:
        application_name (string, required): Name of the DBOS application
        schedule_name (string, required): Name of the schedule to resume

    Returns:
        message (string): Confirmation message
        schedule_name (string): The resumed schedule name
    """
    await client.resume_schedule(
        application_name=application_name,
        schedule_name=schedule_name,
    )
    return {
        "message": "Schedule resumed",
        "schedule_name": schedule_name,
    }


@mcp.tool()
async def trigger_schedule(
    application_name: str,
    schedule_name: str,
) -> dict[str, Any]:
    """Manually trigger a schedule to run its workflow immediately.

    This does not affect the schedule's regular cron timing.

    Args:
        application_name (string, required): Name of the DBOS application
        schedule_name (string, required): Name of the schedule to trigger

    Returns:
        workflow_id (string): The ID of the triggered workflow
        schedule_name (string): The triggered schedule name
    """
    result = await client.trigger_schedule(
        application_name=application_name,
        schedule_name=schedule_name,
    )
    return {
        "workflow_id": result.get("workflowId"),
        "schedule_name": schedule_name,
    }


@mcp.tool()
async def list_application_versions(
    application_name: str,
) -> dict[str, Any]:
    """List all versions of an application from DBOS Conductor.

    Each time an application connects with a new version string, a new version
    is recorded. Use set_latest_application_version to control which version
    is considered current.

    Args:
        application_name (string, required): Name of the DBOS application

    Returns:
        versions: Array of version objects, each containing:
            - versionId (string): Unique identifier for this version
            - versionName (string): The version string
            - versionTimestamp (string): Version timestamp (ISO 8601)
            - createdAt (string): When this version was first seen (ISO 8601)
        count (int): Number of versions returned
        application (string): Name of the application queried
    """
    versions = await client.list_application_versions(
        application_name=application_name,
    )
    return {
        "versions": versions,
        "count": len(versions),
        "application": application_name,
    }


@mcp.tool()
async def set_latest_application_version(
    application_name: str,
    version_name: str,
) -> dict[str, Any]:
    """Set the latest version for an application in DBOS Conductor.

    This controls which version is considered current. Useful for rolling
    back to a previous version or promoting a specific version.

    Args:
        application_name (string, required): Name of the DBOS application
        version_name (string, required): The version string to set as latest

    Returns:
        message (string): Confirmation message
        version_name (string): The version that was set as latest
    """
    await client.set_latest_application_version(
        application_name=application_name,
        version_name=version_name,
    )
    return {
        "message": f"Latest version set to {version_name}",
        "version_name": version_name,
    }


@mcp.tool()
async def create_license_key() -> dict[str, Any]:
    """Create a limited-time trial license key for a self-hosted DBOS Conductor.

    This is a trial key: it expires after a limited time (see expires_at). A
    self-hosted Conductor needs a license key to start: pass it as the
    DBOS_CONDUCTOR_LICENSE_KEY environment variable. DBOS Cloud issues the key
    to the logged-in user's organization and decides its type and how long it
    lasts. The organization's plan may limit how many keys it can create.

    Each call creates a new key, so only call this when the user asks for one.
    When you give the user the key, tell them it is a limited-time trial key
    and when it expires. The key is a secret and is not shown again: give it to
    the user once, and do not write it to files or logs unless they ask you to.

    Returns:
        license_key (string): The limited-time trial key. Pass it to self-hosted Conductor as DBOS_CONDUCTOR_LICENSE_KEY
        key_id (string): Identifier for the key, safe to share (e.g., with DBOS support)
        key_type (string): The kind of license (e.g., "free" or "pro")
        created_at (string): When the key was created (ISO 8601)
        expires_at (string, optional): When the trial key expires (ISO 8601); null if it does not expire
        organization (string): The organization the key was issued to
        message (string): Confirmation message
    """
    result = await client.create_license_key()
    expires_at = result.get("expiration_date")
    expiry = f"It expires {expires_at}." if expires_at else "It does not expire."
    return {
        "message": (
            f"License key created for organization {result['organization']}. "
            f"{expiry} Pass it to self-hosted Conductor as DBOS_CONDUCTOR_LICENSE_KEY. "
            "It will not be shown again."
        ),
        "license_key": result["key"],
        "key_id": result.get("key_id"),
        "key_type": result.get("key_type"),
        "created_at": result.get("created_at"),
        "expires_at": expires_at,
        "organization": result["organization"],
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
